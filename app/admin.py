
from django.contrib import admin, messages
from django.utils import timezone
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count

from .models import (
    PDFToolCategory,
    PDFToolChoices,
    PDFTaskStatus,
    PDFDocument,
    PDFTask,
    PDFProcessingHistory,
    PDFTaskLog,
    PDFToolSettings,
    PDFSubscriptionPlan,
    PDFUserSubscription,
    PDFUsageStatistics,
    PDFDailyUsage,
    PDFShareLink,
    PDFSecurityAuditLog,
    PDFAIResult,
    PDFPayment,
    PDFAdminSettings,
)


# ==========================================================
# 1. ADMIN SITE CONFIGURATION
# ==========================================================

admin.site.site_header = "PDF Platform Administration"
admin.site.site_title = "PDF Admin"
admin.site.index_title = "PDF Management Dashboard"


# ==========================================================
# 2. COMMON ADMIN DISPLAY HELPERS
# ==========================================================

def status_badge(status):
    colors = {
        "pending": "#64748b",
        "queued": "#2563eb",
        "processing": "#d97706",
        "completed": "#16a34a",
        "failed": "#dc2626",
        "cancelled": "#64748b",
        "expired": "#9333ea",
        "active": "#16a34a",
        "inactive": "#64748b",
        "success": "#16a34a",
        "refunded": "#9333ea",
        "infected": "#dc2626",
        "clean": "#16a34a",
        "error": "#dc2626",
        "warning": "#d97706",
        "info": "#2563eb",
    }

    color = colors.get(status, "#475569")

    return format_html(
        '<span style="background:{};color:white;'
        'padding:4px 10px;border-radius:20px;'
        'font-size:11px;font-weight:600;">{}</span>',
        color,
        status.replace("_", " ").upper()
    )


# ==========================================================
# 3. PDF DOCUMENT ADMIN
# ==========================================================

@admin.register(PDFDocument)
class PDFDocumentAdmin(admin.ModelAdmin):

    list_display = (
        "original_name",
        "user",
        "document_type",
        "file_size_display",
        "page_count",
        "scan_status_display",
        "is_temporary",
        "uploaded_at",
        "expires_at",
    )

    list_filter = (
        "document_type",
        "scan_status",
        "is_temporary",
        "is_encrypted",
        "is_deleted",
        "uploaded_at",
    )

    search_fields = (
        "original_name",
        "user__username",
        "user__email",
        "file_hash",
    )

    readonly_fields = (
        "id",
        "file_size",
        "file_hash",
        "uploaded_at",
        "deleted_at",
        "size_mb_display",
        "file_link",
    )

    list_per_page = 30

    date_hierarchy = "uploaded_at"

    ordering = ("-uploaded_at",)

    actions = (
        "mark_as_temporary",
        "mark_as_permanent",
        "mark_as_clean",
    )

    fieldsets = (
        ("Document Information", {
            "fields": (
                "id",
                "user",
                "original_name",
                "file",
                "file_link",
                "document_type",
                "file_extension",
                "mime_type",
            )
        }),
        ("File Details", {
            "fields": (
                "file_size",
                "size_mb_display",
                "page_count",
                "file_hash",
            )
        }),
        ("Security", {
            "fields": (
                "scan_status",
                "is_encrypted",
                "is_deleted",
            )
        }),
        ("Storage & Expiry", {
            "fields": (
                "is_temporary",
                "uploaded_at",
                "expires_at",
                "deleted_at",
            )
        }),
    )

    @admin.display(description="File Size")
    def file_size_display(self, obj):
        return f"{obj.size_mb} MB"

    @admin.display(description="Size in MB")
    def size_mb_display(self, obj):
        return f"{obj.size_mb} MB"

    @admin.display(description="Scan Status")
    def scan_status_display(self, obj):
        return status_badge(obj.scan_status)

    @admin.display(description="Open File")
    def file_link(self, obj):
        if obj.file:
            return format_html(
                '<a href="{}" target="_blank" rel="noopener">'
                'View stored file</a>',
                obj.file.url
            )
        return "No file"

    @admin.action(description="Mark selected documents as temporary")
    def mark_as_temporary(self, request, queryset):
        updated = queryset.update(is_temporary=True)
        self.message_user(
            request,
            f"{updated} documents marked temporary.",
            messages.SUCCESS
        )

    @admin.action(description="Mark selected documents as permanent")
    def mark_as_permanent(self, request, queryset):
        updated = queryset.update(is_temporary=False)
        self.message_user(
            request,
            f"{updated} documents marked permanent.",
            messages.SUCCESS
        )

    @admin.action(description="Mark selected documents as clean")
    def mark_as_clean(self, request, queryset):
        updated = queryset.update(scan_status="clean")
        self.message_user(
            request,
            f"{updated} documents marked clean.",
            messages.SUCCESS
        )


# ==========================================================
# 4. PDF TASK ADMIN
# ==========================================================

@admin.register(PDFTask)
class PDFTaskAdmin(admin.ModelAdmin):

    list_display = (
        "short_task_id",
        "user",
        "tool_display",
        "tool_category",
        "status_display",
        "priority",
        "progress_display",
        "input_files_count",
        "created_at",
    )

    list_filter = (
        "status",
        "tool_category",
        "tool",
        "priority",
        "created_at",
    )

    search_fields = (
        "id",
        "user__username",
        "user__email",
        "title",
        "error_message",
        "worker_id",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
        "processing_duration_display",
        "compression_percentage_display",
    )

    filter_horizontal = ("input_files",)

    list_per_page = 30

    date_hierarchy = "created_at"

    ordering = ("-created_at",)

    actions = (
        "cancel_pending_tasks",
        "retry_failed_tasks",
    )

    fieldsets = (
        ("Task Information", {
            "fields": (
                "id",
                "user",
                "title",
                "tool_category",
                "tool",
                "input_files",
                "output_file",
            )
        }),
        ("Processing", {
            "fields": (
                "status",
                "priority",
                "progress",
                "total_pages",
                "processed_pages",
                "input_size",
                "output_size",
                "processing_duration_display",
                "compression_percentage_display",
            )
        }),
        ("Execution Details", {
            "fields": (
                "worker_id",
                "retry_count",
                "max_retries",
                "idempotency_key",
                "options",
            )
        }),
        ("Errors", {
            "fields": (
                "error_code",
                "error_message",
            )
        }),
        ("Timestamps", {
            "fields": (
                "processing_started_at",
                "processing_completed_at",
                "expires_at",
                "created_at",
                "updated_at",
            )
        }),
    )

    @admin.display(description="Task ID")
    def short_task_id(self, obj):
        return str(obj.id)[:8]

    @admin.display(description="Tool")
    def tool_display(self, obj):
        return obj.get_tool_display()

    @admin.display(description="Status")
    def status_display(self, obj):
        return status_badge(obj.status)

    @admin.display(description="Progress")
    def progress_display(self, obj):
        color = "#16a34a" if obj.progress == 100 else "#2563eb"

        return format_html(
            '<div style="width:110px;background:#e2e8f0;'
            'border-radius:10px;overflow:hidden;">'
            '<div style="width:{}%;background:{};height:9px;"></div>'
            '</div><small>{}%</small>',
            obj.progress,
            color,
            obj.progress,
        )

    @admin.display(description="Input Files")
    def input_files_count(self, obj):
        return obj.input_files.count()

    @admin.display(description="Processing Time")
    def processing_duration_display(self, obj):
        duration = obj.processing_duration

        if duration is not None:
            return f"{duration:.2f} seconds"

        return "Not completed"

    @admin.display(description="Compression")
    def compression_percentage_display(self, obj):
        if obj.tool == "compress":
            return f"{obj.compression_percentage}%"

        return "-"

    @admin.action(description="Cancel selected pending/queued tasks")
    def cancel_pending_tasks(self, request, queryset):

        updated = 0

        for task in queryset.filter(
            status__in=["pending", "queued"]
        ):
            task.status = "cancelled"
            task.processing_completed_at = timezone.now()
            task.save(update_fields=[
                "status",
                "processing_completed_at",
                "updated_at",
            ])
            updated += 1

        self.message_user(
            request,
            f"{updated} tasks cancelled.",
            messages.SUCCESS
        )

    @admin.action(description="Retry selected failed tasks")
    def retry_failed_tasks(self, request, queryset):

        updated = 0

        for task in queryset.filter(status="failed"):
            if task.retry_count >= task.max_retries:
                continue

            task.status = "pending"
            task.progress = 0
            task.error_message = ""
            task.error_code = ""
            task.processing_started_at = None
            task.processing_completed_at = None
            task.worker_id = ""
            task.retry_count += 1

            task.save(update_fields=[
                "status",
                "progress",
                "error_message",
                "error_code",
                "processing_started_at",
                "processing_completed_at",
                "worker_id",
                "retry_count",
                "updated_at",
            ])

            updated += 1

        self.message_user(
            request,
            f"{updated} failed tasks reset for retry.",
            messages.SUCCESS
        )


# ==========================================================
# 5. PROCESSING HISTORY ADMIN
# ==========================================================

@admin.register(PDFProcessingHistory)
class PDFProcessingHistoryAdmin(admin.ModelAdmin):

    list_display = (
        "action",
        "user",
        "task",
        "created_at",
    )

    list_filter = (
        "action",
        "created_at",
    )

    search_fields = (
        "user__username",
        "task__id",
        "description",
    )

    readonly_fields = (
        "user",
        "task",
        "action",
        "description",
        "metadata",
        "created_at",
    )

    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False


# ==========================================================
# 6. TASK LOG ADMIN
# ==========================================================

@admin.register(PDFTaskLog)
class PDFTaskLogAdmin(admin.ModelAdmin):

    list_display = (
        "task",
        "level_display",
        "message_preview",
        "created_at",
    )

    list_filter = (
        "level",
        "created_at",
    )

    search_fields = (
        "task__id",
        "message",
    )

    readonly_fields = (
        "task",
        "level",
        "message",
        "metadata",
        "created_at",
    )

    @admin.display(description="Level")
    def level_display(self, obj):
        return status_badge(obj.level)

    @admin.display(description="Message")
    def message_preview(self, obj):
        return obj.message[:100]

    def has_add_permission(self, request):
        return False


# ==========================================================
# 7. PDF TOOL SETTINGS ADMIN
# ==========================================================

@admin.register(PDFToolSettings)
class PDFToolSettingsAdmin(admin.ModelAdmin):

    list_display = (
        "tool_display",
        "category",
        "is_active",
        "is_premium",
        "max_upload_size_mb",
        "max_files_per_task",
        "max_pages_per_task",
        "timeout_seconds",
    )

    list_filter = (
        "category",
        "is_active",
        "is_premium",
    )

    search_fields = (
        "tool",
        "description",
    )

    list_editable = (
        "is_active",
        "is_premium",
        "max_upload_size_mb",
        "max_files_per_task",
    )

    actions = (
        "activate_tools",
        "deactivate_tools",
        "make_premium",
        "make_free",
    )

    @admin.display(description="Tool Name")
    def tool_display(self, obj):
        return obj.get_tool_display()

    @admin.action(description="Activate selected tools")
    def activate_tools(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f"{count} tools activated.")

    @admin.action(description="Deactivate selected tools")
    def deactivate_tools(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f"{count} tools deactivated.")

    @admin.action(description="Mark selected tools as premium")
    def make_premium(self, request, queryset):
        count = queryset.update(is_premium=True)
        self.message_user(request, f"{count} tools marked premium.")

    @admin.action(description="Mark selected tools as free")
    def make_free(self, request, queryset):
        count = queryset.update(is_premium=False)
        self.message_user(request, f"{count} tools marked free.")


# ==========================================================
# 8. SUBSCRIPTION PLAN ADMIN
# ==========================================================

@admin.register(PDFSubscriptionPlan)
class PDFSubscriptionPlanAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "plan_type",
        "price",
        "currency",
        "daily_task_limit",
        "monthly_task_limit",
        "max_file_size_mb",
        "storage_limit_mb",
        "is_active",
    )

    list_filter = (
        "plan_type",
        "is_active",
        "batch_processing",
        "priority_processing",
        "api_access",
    )

    search_fields = (
        "name",
        "slug",
        "description",
    )

    list_editable = (
        "price",
        "is_active",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        ("Plan Details", {
            "fields": (
                "name",
                "slug",
                "plan_type",
                "description",
                "is_active",
            )
        }),
        ("Pricing", {
            "fields": (
                "price",
                "currency",
                "billing_days",
            )
        }),
        ("Usage Limits", {
            "fields": (
                "daily_task_limit",
                "monthly_task_limit",
                "max_file_size_mb",
                "max_files_per_task",
                "max_pages_per_task",
                "storage_limit_mb",
                "ai_credits",
            )
        }),
        ("Features", {
            "fields": (
                "batch_processing",
                "priority_processing",
                "cloud_integrations",
                "api_access",
            )
        }),
        ("Timestamps", {
            "fields": (
                "created_at",
                "updated_at",
            )
        }),
    )


# ==========================================================
# 9. USER SUBSCRIPTION ADMIN
# ==========================================================

@admin.register(PDFUserSubscription)
class PDFUserSubscriptionAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "plan",
        "status_display",
        "started_at",
        "expires_at",
        "auto_renew",
        "validity_display",
    )

    list_filter = (
        "status",
        "plan",
        "auto_renew",
        "started_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "payment_reference",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "validity_display",
    )

    date_hierarchy = "started_at"

    @admin.display(description="Status")
    def status_display(self, obj):
        return status_badge(obj.status)

    @admin.display(description="Subscription Valid")
    def validity_display(self, obj):
        return status_badge(
            "active" if obj.is_valid else "expired"
        )


# ==========================================================
# 10. USAGE STATISTICS ADMIN
# ==========================================================

@admin.register(PDFUsageStatistics)
class PDFUsageStatisticsAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "total_tasks",
        "completed_tasks",
        "failed_tasks",
        "total_uploaded_mb",
        "total_processed_mb",
        "total_pages_processed",
        "last_used",
    )

    search_fields = (
        "user__username",
        "user__email",
    )

    readonly_fields = (
        "user",
        "total_tasks",
        "completed_tasks",
        "failed_tasks",
        "cancelled_tasks",
        "total_uploaded_bytes",
        "total_processed_bytes",
        "total_pages_processed",
        "total_ai_credits_used",
        "last_used",
        "updated_at",
    )

    @admin.display(description="Uploaded MB")
    def total_uploaded_mb(self, obj):
        return round(obj.total_uploaded_bytes / (1024 * 1024), 2)

    @admin.display(description="Processed MB")
    def total_processed_mb(self, obj):
        return round(obj.total_processed_bytes / (1024 * 1024), 2)


# ==========================================================
# 11. DAILY USAGE ADMIN
# ==========================================================

@admin.register(PDFDailyUsage)
class PDFDailyUsageAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "date",
        "tasks_used",
        "pages_processed",
        "uploaded_mb",
        "ai_credits_used",
    )

    list_filter = ("date",)

    search_fields = (
        "user__username",
        "user__email",
    )

    readonly_fields = (
        "user",
        "date",
        "tasks_used",
        "pages_processed",
        "uploaded_bytes",
        "ai_credits_used",
    )

    date_hierarchy = "date"

    @admin.display(description="Uploaded MB")
    def uploaded_mb(self, obj):
        return round(obj.uploaded_bytes / (1024 * 1024), 2)


# ==========================================================
# 12. PDF SHARE LINK ADMIN
# ==========================================================

@admin.register(PDFShareLink)
class PDFShareLinkAdmin(admin.ModelAdmin):

    list_display = (
        "document",
        "user",
        "short_token",
        "download_count",
        "max_downloads",
        "expires_at",
        "status_display",
    )

    list_filter = (
        "is_active",
        "created_at",
        "expires_at",
    )

    search_fields = (
        "document__original_name",
        "user__username",
        "token",
    )

    readonly_fields = (
        "id",
        "token",
        "created_at",
        "validity_display",
    )

    @admin.display(description="Token")
    def short_token(self, obj):
        return obj.token[:12] + "..."

    @admin.display(description="Status")
    def status_display(self, obj):
        return status_badge(
            "active" if obj.is_valid else "expired"
        )

    @admin.display(description="Validity")
    def validity_display(self, obj):
        return status_badge(
            "active" if obj.is_valid else "expired"
        )


# ==========================================================
# 13. SECURITY AUDIT ADMIN
# ==========================================================

@admin.register(PDFSecurityAuditLog)
class PDFSecurityAuditLogAdmin(admin.ModelAdmin):

    list_display = (
        "event_type",
        "user",
        "ip_address",
        "description_preview",
        "created_at",
    )

    list_filter = (
        "event_type",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "ip_address",
        "description",
    )

    readonly_fields = (
        "user",
        "event_type",
        "description",
        "ip_address",
        "user_agent",
        "metadata",
        "created_at",
    )

    date_hierarchy = "created_at"

    @admin.display(description="Description")
    def description_preview(self, obj):
        return obj.description[:80]

    def has_add_permission(self, request):
        return False


# ==========================================================
# 14. AI RESULTS ADMIN
# ==========================================================

@admin.register(PDFAIResult)
class PDFAIResultAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "task",
        "result_type",
        "source_language",
        "target_language",
        "pages_processed",
        "credits_used",
        "created_at",
    )

    list_filter = (
        "result_type",
        "source_language",
        "target_language",
        "created_at",
    )

    search_fields = (
        "user__username",
        "task__id",
        "result_text",
    )

    readonly_fields = (
        "created_at",
    )


# ==========================================================
# 15. PAYMENT ADMIN
# ==========================================================

@admin.register(PDFPayment)
class PDFPaymentAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "amount",
        "currency",
        "provider",
        "status_display",
        "provider_payment_id",
        "created_at",
        "verified_at",
    )

    list_filter = (
        "status",
        "provider",
        "currency",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "provider_order_id",
        "provider_payment_id",
    )

    readonly_fields = (
        "user",
        "subscription",
        "amount",
        "currency",
        "provider",
        "provider_order_id",
        "provider_payment_id",
        "status",
        "verified_at",
        "created_at",
        "updated_at",
    )

    date_hierarchy = "created_at"

    @admin.display(description="Payment Status")
    def status_display(self, obj):
        return status_badge(obj.status)

    def has_add_permission(self, request):
        return False


# ==========================================================
# 16. GLOBAL PLATFORM SETTINGS ADMIN
# ==========================================================

@admin.register(PDFAdminSettings)
class PDFAdminSettingsAdmin(admin.ModelAdmin):

    list_display = (
        "maintenance_mode",
        "allow_guest_uploads",
        "allow_user_registration",
        "default_file_expiry_hours",
        "max_global_upload_size_mb",
        "max_concurrent_tasks",
        "updated_at",
    )

    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        # Allow creation of the initial settings record.
        return not PDFAdminSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False












from django.contrib import admin
from .models import PDFCompressionPreset

@admin.register(PDFCompressionPreset)
class PDFCompressionPresetAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "level",
        "image_dpi",
        "jpeg_quality",
        "is_active",
        "is_default",
    )

    list_filter = (
        "level",
        "is_active",
        "is_default",
    )

    search_fields = (
        "name",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }


















































from django.contrib import admin
from .models import PDFCompressionRequest


@admin.register(PDFCompressionRequest)
class PDFCompressionRequestAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "user",
        "original_filename",
        "original_size_mb",
        "target_size_mb",
        "compressed_size_mb",
        "compression_percentage",
        "quality",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "quality",
        "created_at",
        "is_expired",
    )

    search_fields = (
        "original_filename",
        "user__username",
        "user__email",
    )

    readonly_fields = (
        "original_size_bytes",
        "compressed_size_bytes",
        "saved_size_bytes",
        "compression_percentage",
        "created_at",
        "updated_at",
        "completed_at",
    )

    ordering = ("-created_at",)

    list_per_page = 25
