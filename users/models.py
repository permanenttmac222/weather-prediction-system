from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType

class UserManager(BaseUserManager):
    def create_user(self, name, password=None, **extra_fields):
        if not name:
            raise ValueError('Username is required')
        
        # Set default permissions
        extra_fields.setdefault('is_staff', True)  # Allow access to admin backend
        
        user = self.model(
            name=name,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        
        # Add basic permissions for new user
        # Get ContentType for related models
        weather_ct = ContentType.objects.get(app_label='weather', model='weathersdata')
        prediction_ct = ContentType.objects.get(app_label='predict', model='weatherprediction')
        
        # Add view permissions
        view_weather = Permission.objects.get(content_type=weather_ct, codename='view_weathersdata')
        view_prediction = Permission.objects.get(content_type=prediction_ct, codename='view_weatherprediction')
        
        user.user_permissions.add(view_weather, view_prediction)
        
        return user

    def create_superuser(self, name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_admin', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(name, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    # Gender choices
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
    ]

    # Basic fields
    id = models.AutoField(primary_key=True, verbose_name='User ID')
    name = models.CharField('Username', max_length=150, unique=True)
    email = models.EmailField('Email', blank=True)
    phone = models.CharField('Phone', max_length=11, blank=True)
    realname = models.CharField('Real Name', max_length=150, blank=True)
    sex = models.CharField('Gender', max_length=1, choices=[('M', 'Male'), ('F', 'Female')], default='M')
    age = models.IntegerField('Age', null=True, blank=True)
    address = models.CharField('Address', max_length=200, blank=True)
    is_active = models.BooleanField('Is Active', default=True)
    is_staff = models.BooleanField('Is Staff', default=False)
    is_admin = models.BooleanField('Is Admin', default=False)
    date_joined = models.DateTimeField('Registration Time', auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'name'
    REQUIRED_FIELDS = []  # Required fields besides name and password

    class Meta:
        db_table = 'user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.name

    def has_perm(self, perm, obj=None):
        "Does the user have a specific permission?"
        if self.is_admin:
            return True
        return super().has_perm(perm, obj)

    def has_module_perms(self, app_label):
        "Does the user have permissions to view the app?"
        if self.is_admin:
            return True
        return super().has_module_perms(app_label)