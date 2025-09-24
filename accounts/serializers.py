from rest_framework import serializers
from .models import User
from .models import OTP ,Profile

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User   # لو عندك CustomUser غيره هنا
        fields = ["first_name", "last_name", "email", "password"]

    def create(self, validated_data):
        user = User.objects.create_user(
            first_name=validated_data["first_name"],
            last_name = validated_data["last_name"],
            email=validated_data["email"],
            password=validated_data["password"],
        )
        return user


# ✅ Change Password
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect")
        return value

    def update(self, instance, validated_data):
        instance.set_password(validated_data["new_password"])
        instance.save()
        return instance


# ✅ Reset Password
class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)

    def save(self):
        email = self.validated_data["email"]
        new_password = self.validated_data["new_password"]

        try:
            user = User.objects.get(email=email)
            user.set_password(new_password)
            user.save()
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")
        


class SendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def create(self, validated_data):
        from django.contrib.auth import get_user_model
        User = get_user_model()

        try:
            user = User.objects.get(email=validated_data["email"])
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")

        code = OTP.generate_code()
        OTP.objects.create(user=user, code=code)

        # حالياً هرجّع الكود في response للتجربة
        return {"email": user.email, "otp": code}


class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField()

    def validate(self, data):
        from django.contrib.auth import get_user_model
        User = get_user_model()

        try:
            user = User.objects.get(email=data["email"])
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")

        otp = OTP.objects.filter(user=user, code=data["code"]).last()
        if not otp or not otp.is_valid():
            raise serializers.ValidationError("Invalid or expired OTP")

        data["user"] = user
        return data
    

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["phone", "address", "bio", "avatar"]
