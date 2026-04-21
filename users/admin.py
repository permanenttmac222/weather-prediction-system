from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# Register your models here.

admin.site.site_header = 'Weather Visualization System'
admin.site.site_title = 'Weather Visualization System'
admin.site.index_title = 'Welcome to Weather Visualization System'

class CustomUserAdmin(UserAdmin):
    list_display = ('name', 'realname', 'is_admin', 'is_staff', 'is_active')
    list_filter = ('is_admin', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('name', 'password')}),
        ('Personal Information', {'fields': ('realname', 'sex', 'age', 'address', 'phone')}),
        ('Permissions', {'fields': ('is_admin', 'is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('name', 'password1', 'password2'),
        }),
    )
    search_fields = ('name', 'realname')
    ordering = ('name',)
    filter_horizontal = ('groups', 'user_permissions',)

admin.site.register(User, CustomUserAdmin)


