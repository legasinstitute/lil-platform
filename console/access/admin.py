"""Django admin is for break-glass/bootstrap only; day-to-day control is the Console UI itself.
The audit log is registered read-only so it can be inspected but never edited."""
from django.contrib import admin

from .models import AuditEntry, ChangeRecord, ConsoleSetting, Grant, Person, Role


class GrantInline(admin.TabularInline):
    model = Grant
    extra = 0


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "title", "is_owner", "suspended_at"]
    list_filter = ["is_owner"]
    search_fields = ["name", "email", "organisation"]
    inlines = [GrantInline]


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["name", "builtin"]
    search_fields = ["name"]


@admin.register(ChangeRecord)
class ChangeRecordAdmin(admin.ModelAdmin):
    list_display = ["at", "area", "action", "target_system", "status", "target"]
    list_filter = ["status", "target_system", "area"]
    search_fields = ["target", "actor_email"]
    readonly_fields = [f.name for f in ChangeRecord._meta.fields]

    def has_add_permission(self, request):
        return False


@admin.register(AuditEntry)
class AuditEntryAdmin(admin.ModelAdmin):
    list_display = ["seq", "at", "actor_email", "action", "target"]
    search_fields = ["actor_email", "action", "target"]
    readonly_fields = [f.name for f in AuditEntry._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ConsoleSetting)
class ConsoleSettingAdmin(admin.ModelAdmin):
    list_display = ["key", "updated_at", "updated_by"]
