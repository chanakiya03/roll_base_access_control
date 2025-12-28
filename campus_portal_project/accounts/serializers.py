from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework.validators import UniqueValidator

User = get_user_model()


# =====================
# SIGNUP SERIALIZER
# =====================
class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    email = serializers.EmailField(
        required=True,
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                message="Email already in use."
            )
        ]
    )

    phone = serializers.CharField(
        required=False,
        allow_blank=True,
        validators=[
            UniqueValidator(
                queryset=User.objects.exclude(phone__isnull=True),
                message="Phone number already in use."
            )
        ]
    )

    class Meta:
        model = User
        fields = ("name", "email", "phone", "user_type", "role", "password")

    def validate(self, data):
        if data.get('user_type') == 'staff' and not data.get('role'):
            raise serializers.ValidationError({"role": "Role is required for staff accounts."})
        return data

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")

        base = validated_data["name"].split()[0].lower()
        count = User.objects.filter(username__startswith=base).count()
        username = f"{base}_{count + 1}"

        user = User(username=username, **validated_data)
        user.set_password(password)
        user.save()
        return user


# =====================
# LOGIN SERIALIZER
# =====================
class LoginSerializer(serializers.Serializer):
    register_id = serializers.CharField()
    name = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        register_id = data.get("register_id")
        name = data.get("name")
        password = data.get("password")

        try:
            user = User.objects.get(register_id=register_id)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid login credentials"]}
            )

        if user.name.strip().lower() != name.strip().lower():
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid login credentials"]}
            )

        if not user.check_password(password):
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid login credentials"]}
            )

        if not user.is_active:
            raise serializers.ValidationError(
                {"non_field_errors": ["User account is inactive"]}
            )

        data["user"] = user
        return data
