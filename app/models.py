
import os
import uuid
import hashlib
import secrets

from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
    FileExtensionValidator,
)
from django.core.exceptions import ValidationError


# ==========================================================
# 1. CONSTANTS AND CHOICES
# ==========================================================

class PDFToolCategory(models.TextChoices):
    ORGANIZE = "organize", "Organize PDF"
    OPTIMIZE = "optimize", "Optimize PDF"
    CONVERT_TO_PDF = "convert_to_pdf", "Convert to PDF"
    CONVERT_FROM_PDF = "convert_from_pdf", "Convert from PDF"
    EDIT = "edit", "Edit PDF"
    SECURITY = "security", "PDF Security"
    INTELLIGENCE = "intelligence", "PDF Intelligence"


class PDFToolChoices(models.TextChoices):

    # Organize

    PDF_MB_REDUCER = "pdf_mb_reducer", "PDF MB Reducer - High Quality"
    MERGE = "merge", "Merge PDF"
    SPLIT = "split", "Split PDF"
    REMOVE_PAGES = "remove_pages", "Remove Pages"
    EXTRACT_PAGES = "extract_pages", "Extract Pages"
    ORGANIZE = "organize", "Organize Pages"
    INSERT_PAGES = "insert_pages", "Insert Pages"
    DUPLICATE_PAGES = "duplicate_pages", "Duplicate Pages"
    SCAN = "scan", "Scan to PDF"

    # Optimize
    COMPRESS = "compress", "Compress PDF"
    REPAIR = "repair", "Repair PDF"
    OCR = "ocr", "OCR PDF"
    FLATTEN = "flatten", "Flatten PDF"
    REMOVE_METADATA = "remove_metadata", "Remove Metadata"
    OPTIMIZE_IMAGES = "optimize_images", "Optimize Images"

    # Convert to PDF
    JPG_TO_PDF = "jpg_to_pdf", "JPG to PDF"
    PNG_TO_PDF = "png_to_pdf", "PNG to PDF"
    WEBP_TO_PDF = "webp_to_pdf", "WEBP to PDF"
    WORD_TO_PDF = "word_to_pdf", "Word to PDF"
    POWERPOINT_TO_PDF = "powerpoint_to_pdf", "PowerPoint to PDF"
    EXCEL_TO_PDF = "excel_to_pdf", "Excel to PDF"
    HTML_TO_PDF = "html_to_pdf", "HTML to PDF"
    TXT_TO_PDF = "txt_to_pdf", "TXT to PDF"

    # Convert from PDF
    PDF_TO_JPG = "pdf_to_jpg", "PDF to JPG"
    PDF_TO_PNG = "pdf_to_png", "PDF to PNG"
    PDF_TO_WORD = "pdf_to_word", "PDF to Word"
    PDF_TO_POWERPOINT = "pdf_to_powerpoint", "PDF to PowerPoint"
    PDF_TO_EXCEL = "pdf_to_excel", "PDF to Excel"
    PDF_TO_PDFA = "pdf_to_pdfa", "PDF to PDF/A"
    PDF_TO_HTML = "pdf_to_html", "PDF to HTML"
    PDF_TO_TXT = "pdf_to_txt", "PDF to TXT"
    PDF_TO_MARKDOWN = "pdf_to_markdown", "PDF to Markdown"

    # Edit
    ROTATE = "rotate", "Rotate PDF"
    PAGE_NUMBERS = "page_numbers", "Add Page Numbers"
    WATERMARK = "watermark", "Add Watermark"
    CROP = "crop", "Crop PDF"
    EDIT = "edit", "Edit PDF"
    ANNOTATE = "annotate", "Annotate PDF"
    FORMS = "forms", "PDF Forms"
    ADD_TEXT = "add_text", "Add Text"
    ADD_IMAGE = "add_image", "Add Image"

    # Security
    UNLOCK = "unlock", "Unlock PDF"
    PROTECT = "protect", "Protect PDF"
    SIGN = "sign", "Sign PDF"
    REDACT = "redact", "Redact PDF"
    COMPARE = "compare", "Compare PDF"
    DIGITAL_SIGNATURE = "digital_signature", "Digital Signature"

    # Intelligence
    SUMMARIZE = "summarize", "AI Summarizer"
    TRANSLATE = "translate", "Translate PDF"
    PDF_QUESTION = "pdf_question", "Ask PDF"
    EXTRACT_TEXT = "extract_text", "Extract Text"
    EXTRACT_TABLES = "extract_tables", "Extract Tables"
    EXTRACT_IMAGES = "extract_images", "Extract Images"


class PDFTaskStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    QUEUED = "queued", "Queued"
    PROCESSING = "processing", "Processing"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"
    CANCELLED = "cancelled", "Cancelled"
    EXPIRED = "expired", "Expired"


# ==========================================================
# 2. FILE UPLOAD FUNCTIONS
# ==========================================================

def pdf_upload_path(instance, filename):

    ext = os.path.splitext(filename)[1].lower()

    return (
        f"pdf_files/{instance.user_id}/"
        f"{uuid.uuid4().hex}{ext}"
    )


def pdf_output_path(instance, filename):

    ext = os.path.splitext(filename)[1].lower()

    return (
        f"pdf_outputs/{instance.user_id}/"
        f"{uuid.uuid4().hex}{ext}"
    )


def validate_positive_size(value):

    if value <= 0:
        raise ValidationError("File size must be greater than zero.")


# ==========================================================
# 3. PDF DOCUMENT MODEL
# ==========================================================

class PDFDocument(models.Model):

    class DocumentType(models.TextChoices):
        INPUT = "input", "Input"
        OUTPUT = "output", "Output"
        INTERMEDIATE = "intermediate", "Intermediate"

    class ScanStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        CLEAN = "clean", "Clean"
        INFECTED = "infected", "Infected"
        FAILED = "failed", "Scan Failed"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_documents"
    )

    original_name = models.CharField(max_length=255)

    file = models.FileField(
        upload_to=pdf_upload_path,
        max_length=500
    )

    document_type = models.CharField(
        max_length=20,
        choices=DocumentType.choices,
        default=DocumentType.INPUT
    )

    file_extension = models.CharField(
        max_length=15,
        blank=True
    )

    mime_type = models.CharField(
        max_length=100,
        default="application/pdf"
    )

    file_size = models.PositiveBigIntegerField(default=0)

    page_count = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    file_hash = models.CharField(
        max_length=64,
        blank=True,
        db_index=True
    )

    scan_status = models.CharField(
        max_length=20,
        choices=ScanStatus.choices,
        default=ScanStatus.PENDING
    )

    is_encrypted = models.BooleanField(default=False)

    is_temporary = models.BooleanField(default=True)

    is_deleted = models.BooleanField(default=False)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True
    )

    deleted_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["-uploaded_at"]
        indexes = [
            models.Index(
                fields=["user", "uploaded_at"],
                name="pdf_user_upload_idx"
            ),
            models.Index(
                fields=["user", "document_type"],
                name="pdf_user_type_idx"
            ),
            models.Index(
                fields=["expires_at"],
                name="pdf_expiry_idx"
            ),
        ]

    def __str__(self):
        return self.original_name

    @property
    def size_mb(self):
        return round(self.file_size / (1024 * 1024), 2)

    @property
    def is_expired(self):
        return bool(
            self.expires_at and self.expires_at <= timezone.now()
        )


# ==========================================================
# 4. PDF PROCESSING TASK
# ==========================================================

class PDFTask(models.Model):

    class Priority(models.IntegerChoices):
        LOW = 1, "Low"
        NORMAL = 2, "Normal"
        HIGH = 3, "High"
        URGENT = 4, "Urgent"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_tasks"
    )

    tool_category = models.CharField(
        max_length=30,
        choices=PDFToolCategory.choices
    )

    tool = models.CharField(
        max_length=40,
        choices=PDFToolChoices.choices
    )

    title = models.CharField(max_length=255, blank=True)

    input_files = models.ManyToManyField(
        PDFDocument,
        related_name="input_tasks",
        blank=True
    )

    output_file = models.ForeignKey(
        PDFDocument,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="output_tasks"
    )

    options = models.JSONField(default=dict, blank=True)

    status = models.CharField(
        max_length=20,
        choices=PDFTaskStatus.choices,
        default=PDFTaskStatus.PENDING,
        db_index=True
    )

    priority = models.PositiveSmallIntegerField(
        choices=Priority.choices,
        default=Priority.NORMAL
    )

    progress = models.PositiveSmallIntegerField(
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    total_pages = models.PositiveIntegerField(default=0)

    processed_pages = models.PositiveIntegerField(default=0)

    input_size = models.PositiveBigIntegerField(default=0)

    output_size = models.PositiveBigIntegerField(default=0)

    error_message = models.TextField(blank=True)

    error_code = models.CharField(max_length=100, blank=True)

    retry_count = models.PositiveSmallIntegerField(default=0)

    max_retries = models.PositiveSmallIntegerField(default=3)

    worker_id = models.CharField(max_length=255, blank=True)

    idempotency_key = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        unique=True
    )

    processing_started_at = models.DateTimeField(
        null=True,
        blank=True
    )

    processing_completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "status"],
                name="pdf_task_user_status"
            ),
            models.Index(
                fields=["tool", "created_at"],
                name="pdf_task_tool_date"
            ),
            models.Index(
                fields=["priority", "created_at"],
                name="pdf_task_priority"
            ),
        ]

    def __str__(self):
        return f"{self.get_tool_display()} - {self.user}"

    @property
    def processing_duration(self):

        if self.processing_started_at and self.processing_completed_at:
            return (
                self.processing_completed_at -
                self.processing_started_at
            ).total_seconds()

        return None

    @property
    def compression_percentage(self):

        if self.input_size > 0 and self.output_size > 0:

            return round(
                (1 - self.output_size / self.input_size) * 100,
                2
            )

        return 0


# ==========================================================
# 5. PDF PROCESSING HISTORY
# ==========================================================

class PDFProcessingHistory(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_history"
    )

    task = models.ForeignKey(
        PDFTask,
        on_delete=models.CASCADE,
        related_name="history"
    )

    action = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "created_at"],
                name="pdf_history_user_date"
            )
        ]

    def __str__(self):
        return f"{self.action} - {self.user}"


# ==========================================================
# 6. PDF TASK EXECUTION LOGS
# ==========================================================

class PDFTaskLog(models.Model):

    class Level(models.TextChoices):
        INFO = "info", "Information"
        WARNING = "warning", "Warning"
        ERROR = "error", "Error"
        DEBUG = "debug", "Debug"

    task = models.ForeignKey(
        PDFTask,
        on_delete=models.CASCADE,
        related_name="logs"
    )

    level = models.CharField(
        max_length=10,
        choices=Level.choices,
        default=Level.INFO
    )

    message = models.TextField()

    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.task_id} - {self.level}"


# ==========================================================
# 7. PDF TOOL SETTINGS
# ==========================================================

class PDFToolSettings(models.Model):

    tool = models.CharField(
        max_length=40,
        choices=PDFToolChoices.choices,
        unique=True
    )

    category = models.CharField(
        max_length=30,
        choices=PDFToolCategory.choices
    )

    description = models.TextField(blank=True)

    icon = models.CharField(max_length=100, blank=True)

    is_active = models.BooleanField(default=True)

    is_premium = models.BooleanField(default=False)

    max_upload_size_mb = models.PositiveIntegerField(default=50)

    max_files_per_task = models.PositiveIntegerField(default=20)

    max_pages_per_task = models.PositiveIntegerField(default=500)

    timeout_seconds = models.PositiveIntegerField(default=300)

    allowed_extensions = models.JSONField(
        default=list,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.get_tool_display()


# ==========================================================
# 8. SUBSCRIPTION PLANS
# ==========================================================

class PDFSubscriptionPlan(models.Model):

    class PlanType(models.TextChoices):
        FREE = "free", "Free"
        PRO = "pro", "Pro"
        BUSINESS = "business", "Business"
        ENTERPRISE = "enterprise", "Enterprise"

    name = models.CharField(max_length=100)

    slug = models.SlugField(unique=True)

    plan_type = models.CharField(
        max_length=20,
        choices=PlanType.choices,
        unique=True
    )

    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    currency = models.CharField(max_length=10, default="INR")

    billing_days = models.PositiveIntegerField(default=30)

    daily_task_limit = models.PositiveIntegerField(default=5)

    monthly_task_limit = models.PositiveIntegerField(default=100)

    max_file_size_mb = models.PositiveIntegerField(default=50)

    max_files_per_task = models.PositiveIntegerField(default=5)

    max_pages_per_task = models.PositiveIntegerField(default=100)

    storage_limit_mb = models.PositiveIntegerField(default=500)

    ai_credits = models.PositiveIntegerField(default=0)

    batch_processing = models.BooleanField(default=False)

    priority_processing = models.BooleanField(default=False)

    cloud_integrations = models.BooleanField(default=False)

    api_access = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# ==========================================================
# 9. USER SUBSCRIPTIONS
# ==========================================================

class PDFUserSubscription(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        PENDING = "pending", "Pending"
        EXPIRED = "expired", "Expired"
        CANCELLED = "cancelled", "Cancelled"
        SUSPENDED = "suspended", "Suspended"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_subscriptions"
    )

    plan = models.ForeignKey(
        PDFSubscriptionPlan,
        on_delete=models.PROTECT,
        related_name="subscriptions"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    started_at = models.DateTimeField(default=timezone.now)

    expires_at = models.DateTimeField()

    auto_renew = models.BooleanField(default=False)

    payment_reference = models.CharField(
        max_length=255,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "status"],
                name="pdf_sub_user_status"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.plan.name}"

    @property
    def is_valid(self):
        return (
            self.status == self.Status.ACTIVE
            and self.expires_at > timezone.now()
        )


# ==========================================================
# 10. PDF USAGE STATISTICS
# ==========================================================

class PDFUsageStatistics(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_statistics"
    )

    total_tasks = models.PositiveIntegerField(default=0)

    completed_tasks = models.PositiveIntegerField(default=0)

    failed_tasks = models.PositiveIntegerField(default=0)

    cancelled_tasks = models.PositiveIntegerField(default=0)

    total_uploaded_bytes = models.PositiveBigIntegerField(default=0)

    total_processed_bytes = models.PositiveBigIntegerField(default=0)

    total_pages_processed = models.PositiveBigIntegerField(default=0)

    total_ai_credits_used = models.PositiveBigIntegerField(default=0)

    last_used = models.DateTimeField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "PDF Usage Statistics"

    def __str__(self):
        return f"PDF Statistics - {self.user}"


# ==========================================================
# 11. DAILY USAGE RECORDS
# ==========================================================

class PDFDailyUsage(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_daily_usage"
    )

    date = models.DateField(default=timezone.localdate)

    tasks_used = models.PositiveIntegerField(default=0)

    pages_processed = models.PositiveIntegerField(default=0)

    uploaded_bytes = models.PositiveBigIntegerField(default=0)

    ai_credits_used = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "date"],
                name="unique_pdf_daily_usage"
            )
        ]
        ordering = ["-date"]

    def __str__(self):
        return f"{self.user} - {self.date}"


# ==========================================================
# 12. SECURE DOWNLOAD LINKS
# ==========================================================

class PDFShareLink(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    document = models.ForeignKey(
        PDFDocument,
        on_delete=models.CASCADE,
        related_name="share_links"
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_share_links"
    )

    token = models.CharField(
        max_length=64,
        unique=True,
        editable=False
    )

    expires_at = models.DateTimeField()

    max_downloads = models.PositiveIntegerField(default=1)

    download_count = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):

        if not self.token:
            self.token = secrets.token_urlsafe(32)

        super().save(*args, **kwargs)

    @property
    def is_valid(self):

        return (
            self.is_active
            and self.expires_at > timezone.now()
            and self.download_count < self.max_downloads
        )

    def __str__(self):
        return f"Share - {self.document.original_name}"


# ==========================================================
# 13. SECURITY AUDIT LOGS
# ==========================================================

class PDFSecurityAuditLog(models.Model):

    class EventType(models.TextChoices):
        UPLOAD = "upload", "File Upload"
        DOWNLOAD = "download", "File Download"
        DELETE = "delete", "File Deleted"
        LOGIN = "login", "Login"
        LOGOUT = "logout", "Logout"
        SHARE = "share", "File Shared"
        PASSWORD = "password", "Password Protection"
        FAILED_ACCESS = "failed_access", "Failed Access"
        TASK = "task", "Task Execution"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pdf_security_logs"
    )

    event_type = models.CharField(
        max_length=30,
        choices=EventType.choices
    )

    description = models.TextField(blank=True)

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )

    user_agent = models.TextField(blank=True)

    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["event_type", "created_at"],
                name="pdf_audit_event_date"
            )
        ]

    def __str__(self):
        return f"{self.event_type} - {self.user}"


# ==========================================================
# 14. AI PROCESSING RESULTS
# ==========================================================

class PDFAIResult(models.Model):

    class ResultType(models.TextChoices):
        SUMMARY = "summary", "Summary"
        TRANSLATION = "translation", "Translation"
        QUESTION = "question", "Question Answer"
        TEXT = "text", "Extracted Text"
        TABLE = "table", "Extracted Tables"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_ai_results"
    )

    task = models.OneToOneField(
        PDFTask,
        on_delete=models.CASCADE,
        related_name="ai_result"
    )

    result_type = models.CharField(
        max_length=20,
        choices=ResultType.choices
    )

    source_language = models.CharField(max_length=20, blank=True)

    target_language = models.CharField(max_length=20, blank=True)

    result_text = models.TextField(blank=True)

    result_data = models.JSONField(default=dict, blank=True)

    pages_processed = models.PositiveIntegerField(default=0)

    credits_used = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.result_type} - {self.user}"


# ==========================================================
# 15. PAYMENT TRANSACTIONS
# ==========================================================

class PDFPayment(models.Model):

    class Status(models.TextChoices):
        CREATED = "created", "Created"
        PENDING = "pending", "Pending"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_payments"
    )

    subscription = models.ForeignKey(
        PDFUserSubscription,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="payments"
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    currency = models.CharField(max_length=10, default="INR")

    provider = models.CharField(max_length=50, blank=True)

    provider_order_id = models.CharField(max_length=255, blank=True)

    provider_payment_id = models.CharField(max_length=255, blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CREATED
    )

    verified_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.amount} {self.currency}"


# ==========================================================
# 16. ADMIN TOOL MANAGEMENT
# ==========================================================

class PDFAdminSettings(models.Model):

    maintenance_mode = models.BooleanField(default=False)

    allow_guest_uploads = models.BooleanField(default=True)

    allow_user_registration = models.BooleanField(default=True)

    default_file_expiry_hours = models.PositiveIntegerField(default=2)

    max_global_upload_size_mb = models.PositiveIntegerField(default=100)

    max_concurrent_tasks = models.PositiveIntegerField(default=10)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "PDF Platform Settings"








# ==========================================================
# 17. PDF COMPRESSION PRESETS
# ==========================================================

class PDFCompressionPreset(models.Model):

    class Level(models.TextChoices):
        HIGH_QUALITY = "high_quality", "High Quality"
        RECOMMENDED = "recommended", "Recommended"
        STRONG = "strong", "Strong Compression"
        EXTREME = "extreme", "Extreme Compression"

    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)

    level = models.CharField(
        max_length=20,
        choices=Level.choices,
        unique=True
    )

    description = models.TextField(blank=True)

    # Image optimization
    image_dpi = models.PositiveIntegerField(
        default=300,
        validators=[MinValueValidator(72), MaxValueValidator(600)]
    )

    minimum_image_dpi = models.PositiveIntegerField(
        default=150,
        validators=[MinValueValidator(36), MaxValueValidator(600)]
    )

    jpeg_quality = models.PositiveSmallIntegerField(
        default=95,
        validators=[MinValueValidator(1), MaxValueValidator(100)]
    )

    image_format = models.CharField(
        max_length=20,
        choices=[
            ("auto", "Automatic"),
            ("jpeg", "JPEG"),
            ("jpeg2000", "JPEG 2000"),
            ("keep", "Keep Original"),
        ],
        default="auto"
    )

    optimize_images = models.BooleanField(default=True)
    downsample_images = models.BooleanField(default=False)
    convert_images_to_jpeg = models.BooleanField(default=False)
    remove_duplicate_images = models.BooleanField(default=True)

    # PDF optimization
    compress_streams = models.BooleanField(default=True)
    compress_fonts = models.BooleanField(default=True)
    subset_fonts = models.BooleanField(default=True)
    remove_unused_objects = models.BooleanField(default=True)
    remove_duplicate_objects = models.BooleanField(default=True)
    linearize_pdf = models.BooleanField(default=False)

    # Preserve original content
    preserve_text = models.BooleanField(default=True)
    preserve_fonts = models.BooleanField(default=True)
    preserve_links = models.BooleanField(default=True)
    preserve_bookmarks = models.BooleanField(default=True)
    preserve_forms = models.BooleanField(default=True)
    preserve_annotations = models.BooleanField(default=True)
    preserve_metadata = models.BooleanField(default=True)
    preserve_color_profile = models.BooleanField(default=True)

    # Metadata
    remove_metadata = models.BooleanField(default=False)
    remove_embedded_files = models.BooleanField(default=False)

    # Safety and quality
    allow_lossy_compression = models.BooleanField(default=False)
    allow_rasterization = models.BooleanField(default=False)

    # Admin controls
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "PDF Compression Preset"
        verbose_name_plural = "PDF Compression Presets"

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()

        if self.minimum_image_dpi > self.image_dpi:
            raise ValidationError({
                "minimum_image_dpi":
                "Minimum DPI cannot exceed the target image DPI."
            })

        if self.is_default:
            existing = PDFCompressionPreset.objects.filter(
                is_default=True
            ).exclude(pk=self.pk)

            if existing.exists():
                raise ValidationError(
                    "Only one compression preset can be default."
                )


# ==========================================================
# 18. PDF COMPRESSION JOB
# ==========================================================

class PDFCompressionJob(models.Model):

    class Mode(models.TextChoices):
        LOSSLESS = "lossless", "Lossless Compression"
        HIGH_QUALITY = "high_quality", "High Quality"
        BALANCED = "balanced", "Balanced Compression"
        MAXIMUM = "maximum", "Maximum Compression"
        TARGET_SIZE = "target_size", "Target File Size"

    class ResultStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        NO_REDUCTION = "no_reduction", "No Size Reduction"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_compression_jobs"
    )

    task = models.OneToOneField(
        PDFTask,
        on_delete=models.CASCADE,
        related_name="compression_job"
    )

    source_document = models.ForeignKey(
        PDFDocument,
        on_delete=models.PROTECT,
        related_name="compression_sources"
    )

    output_document = models.ForeignKey(
        PDFDocument,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="compression_outputs"
    )

    preset = models.ForeignKey(
        PDFCompressionPreset,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="compression_jobs"
    )

    mode = models.CharField(
        max_length=20,
        choices=Mode.choices,
        default=Mode.HIGH_QUALITY
    )

    # Target size
    target_size_kb = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    target_size_mb = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0.01)]
    )

    target_size_met = models.BooleanField(default=False)

    # Compression configuration snapshot
    compression_options = models.JSONField(
        default=dict,
        blank=True
    )

    # Original file information
    original_size_bytes = models.PositiveBigIntegerField(default=0)

    original_page_count = models.PositiveIntegerField(default=0)

    original_file_hash = models.CharField(
        max_length=64,
        blank=True
    )

    # Compressed file information
    compressed_size_bytes = models.PositiveBigIntegerField(default=0)

    compressed_page_count = models.PositiveIntegerField(default=0)

    compressed_file_hash = models.CharField(
        max_length=64,
        blank=True
    )

    # Compression statistics
    saved_bytes = models.BigIntegerField(default=0)

    saved_percentage = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        default=0
    )

    compression_ratio = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=0
    )

    # Quality report
    quality_score = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    text_preserved = models.BooleanField(default=True)
    links_preserved = models.BooleanField(default=True)
    bookmarks_preserved = models.BooleanField(default=True)
    forms_preserved = models.BooleanField(default=True)

    # Processing
    status = models.CharField(
        max_length=20,
        choices=ResultStatus.choices,
        default=ResultStatus.PENDING,
        db_index=True
    )

    engine_name = models.CharField(max_length=100, blank=True)
    engine_version = models.CharField(max_length=50, blank=True)

    processing_time_seconds = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0
    )

    attempts = models.PositiveSmallIntegerField(default=0)

    error_message = models.TextField(blank=True)

    report = models.JSONField(default=dict, blank=True)

    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "created_at"],
                name="pdf_comp_user_date"
            ),
            models.Index(
                fields=["user", "status"],
                name="pdf_comp_user_status"
            ),
        ]

    def __str__(self):
        return f"Compression - {self.user} - {self.id}"

    @property
    def original_size_mb(self):
        return round(self.original_size_bytes / (1024 * 1024), 2)

    @property
    def compressed_size_mb(self):
        return round(self.compressed_size_bytes / (1024 * 1024), 2)

    @property
    def original_size_kb(self):
        return round(self.original_size_bytes / 1024, 2)

    @property
    def compressed_size_kb(self):
        return round(self.compressed_size_bytes / 1024, 2)

    @property
    def is_reduced(self):
        return (
            self.compressed_size_bytes > 0
            and self.compressed_size_bytes < self.original_size_bytes
        )

    def calculate_statistics(self):

        if self.original_size_bytes <= 0:
            return

        self.saved_bytes = (
            self.original_size_bytes - self.compressed_size_bytes
        )

        self.saved_percentage = round(
            (
                self.saved_bytes /
                self.original_size_bytes
            ) * 100,
            2
        )

        if self.compressed_size_bytes > 0:
            self.compression_ratio = round(
                self.original_size_bytes /
                self.compressed_size_bytes,
                4
            )

    def save(self, *args, **kwargs):
        if self.original_size_bytes and self.compressed_size_bytes:
            self.calculate_statistics()

        super().save(*args, **kwargs)


# ==========================================================
# 19. COMPRESSION ATTEMPT HISTORY
# ==========================================================

class PDFCompressionAttempt(models.Model):

    class Strategy(models.TextChoices):
        LOSSLESS = "lossless", "Lossless Optimization"
        IMAGE = "image", "Image Optimization"
        FONT = "font", "Font Optimization"
        STREAM = "stream", "Stream Compression"
        METADATA = "metadata", "Metadata Removal"
        DOWNSAMPLE = "downsample", "Image Downsampling"
        REBUILD = "rebuild", "PDF Rebuilding"

    class Status(models.TextChoices):
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        SKIPPED = "skipped", "Skipped"

    compression_job = models.ForeignKey(
        PDFCompressionJob,
        on_delete=models.CASCADE,
        related_name="attempt_history"
    )

    attempt_number = models.PositiveSmallIntegerField(default=1)

    strategy = models.CharField(
        max_length=20,
        choices=Strategy.choices
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUCCESS
    )

    input_size_bytes = models.PositiveBigIntegerField(default=0)

    output_size_bytes = models.PositiveBigIntegerField(default=0)

    saved_bytes = models.BigIntegerField(default=0)

    quality_settings = models.JSONField(default=dict, blank=True)

    details = models.TextField(blank=True)

    error_message = models.TextField(blank=True)

    processing_time_seconds = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["attempt_number", "created_at"]
        indexes = [
            models.Index(
                fields=["compression_job", "attempt_number"],
                name="pdf_comp_attempt_idx"
            )
        ]

    def __str__(self):
        return f"{self.strategy} - Attempt {self.attempt_number}"


# ==========================================================
# 20. GLOBAL PDF COMPRESSION SETTINGS
# ==========================================================

class PDFCompressionSettings(models.Model):

    enabled = models.BooleanField(default=True)

    default_preset = models.ForeignKey(
        PDFCompressionPreset,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="default_settings"
    )

    default_mode = models.CharField(
        max_length=20,
        choices=PDFCompressionJob.Mode.choices,
        default=PDFCompressionJob.Mode.HIGH_QUALITY
    )

    # Upload limits
    max_file_size_mb = models.PositiveIntegerField(default=100)

    max_pages = models.PositiveIntegerField(default=500)

    max_files_per_job = models.PositiveIntegerField(default=1)

    # Processing limits
    max_processing_time_seconds = models.PositiveIntegerField(default=600)

    max_compression_attempts = models.PositiveSmallIntegerField(default=5)

    # Quality protection
    preserve_text_by_default = models.BooleanField(default=True)

    preserve_fonts_by_default = models.BooleanField(default=True)

    preserve_links_by_default = models.BooleanField(default=True)

    preserve_bookmarks_by_default = models.BooleanField(default=True)

    prevent_larger_output = models.BooleanField(default=True)

    allow_lossy_compression = models.BooleanField(default=True)

    allow_extreme_compression = models.BooleanField(default=False)

    # File retention
    delete_original_after_days = models.PositiveIntegerField(default=0)

    delete_output_after_days = models.PositiveIntegerField(default=7)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "PDF Compression Settings"
        verbose_name_plural = "PDF Compression Settings"

    def __str__(self):
        return "Global PDF Compression Settings"
def clean(self):
    super().clean()

    if self.mode == self.Mode.TARGET_SIZE:
        if not self.target_size_kb and not self.target_size_mb:
            raise ValidationError({
                "target_size_kb":
                    "Enter a target file size."
            })

    if self.target_size_kb and self.target_size_mb:
        raise ValidationError(
            "Choose either KB or MB, not both."
        )













import os
import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError


def original_pdf_upload_path(instance, filename):
    ext = os.path.splitext(filename)[1].lower() or ".pdf"
    return (
        f"pdf_compression/original/"
        f"{instance.user_id}/{uuid.uuid4().hex}{ext}"
    )


def compressed_pdf_upload_path(instance, filename):
    return (
        f"pdf_compression/compressed/"
        f"{instance.user_id}/{uuid.uuid4().hex}.pdf"
    )


class PDFCompressionRequest(models.Model):

    class Status(models.TextChoices):
        UPLOADED = "UPLOADED", "Uploaded"
        PROCESSING = "PROCESSING", "Processing"
        COMPLETED = "COMPLETED", "Completed"
        FAILED = "FAILED", "Failed"
        NO_REDUCTION = "NO_REDUCTION", "No Reduction"

    class Quality(models.TextChoices):
        HIGH_QUALITY = "HIGH_QUALITY", "High Quality"
        RECOMMENDED = "RECOMMENDED", "Recommended"
        BALANCED = "BALANCED", "Balanced"
        STRONG = "STRONG", "Strong Compression"
        EXTREME = "EXTREME", "Extreme Compression"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pdf_compression_requests"
    )

    original_pdf = models.FileField(
        upload_to=original_pdf_upload_path
    )

    original_filename = models.CharField(
        max_length=255,
        blank=True
    )

    original_size_bytes = models.PositiveBigIntegerField(
        default=0
    )

    target_size_mb = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )

    quality = models.CharField(
        max_length=20,
        choices=Quality.choices,
        default=Quality.RECOMMENDED
    )

    image_dpi = models.PositiveSmallIntegerField(
        default=300,
        validators=[
            MinValueValidator(36),
            MaxValueValidator(1200)
        ]
    )

    image_quality = models.PositiveSmallIntegerField(
        default=85,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(100)
        ]
    )

    preserve_text = models.BooleanField(default=True)
    preserve_links = models.BooleanField(default=True)
    preserve_bookmarks = models.BooleanField(default=True)
    preserve_forms = models.BooleanField(default=True)

    remove_metadata = models.BooleanField(default=False)

    compressed_pdf = models.FileField(
        upload_to=compressed_pdf_upload_path,
        blank=True,
        null=True
    )

    compressed_size_bytes = models.PositiveBigIntegerField(
        default=0
    )

    compression_percentage = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        default=Decimal("0.00")
    )

    saved_size_bytes = models.PositiveBigIntegerField(
        default=0
    )

    actual_target_reached = models.BooleanField(default=False)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UPLOADED
    )

    progress = models.PositiveSmallIntegerField(default=0)

    error_message = models.TextField(blank=True)

    compression_engine = models.CharField(
        max_length=100,
        default="PyMuPDF + Pillow Advanced Engine"
    )

    compression_attempts = models.PositiveSmallIntegerField(
        default=0
    )

    processing_time_seconds = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00")
    )

    is_valid_pdf = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    is_expired = models.BooleanField(default=False)

    expires_at = models.DateTimeField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    completed_at = models.DateTimeField(
        blank=True,
        null=True
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["is_deleted", "is_expired"]),
        ]

    def __str__(self):
        return (
            f"{self.original_filename or 'PDF'} - "
            f"{self.get_status_display()}"
        )

    @property
    def original_size_mb(self):
        return round(
            self.original_size_bytes / (1024 * 1024), 2
        )

    @property
    def compressed_size_mb(self):
        return round(
            self.compressed_size_bytes / (1024 * 1024), 2
        )

    @property
    def saved_size_mb(self):
        return round(
            self.saved_size_bytes / (1024 * 1024), 2
        )

    def clean(self):
        super().clean()

        if self.target_size_mb <= 0:
            raise ValidationError({
                "target_size_mb": "Target size must be greater than zero."
            })

        if self.progress > 100:
            raise ValidationError({
                "progress": "Progress cannot exceed 100."
            })

    def save(self, *args, **kwargs):

        if self.original_pdf:
            if not self.original_filename:
                self.original_filename = os.path.basename(
                    self.original_pdf.name
                )

            try:
                self.original_size_bytes = self.original_pdf.size
            except (OSError, ValueError):
                pass

        if self.compressed_pdf:
            try:
                self.compressed_size_bytes = self.compressed_pdf.size
            except (OSError, ValueError):
                pass

        if self.original_size_bytes:
            self.saved_size_bytes = max(
                0,
                self.original_size_bytes -
                self.compressed_size_bytes
            )

            self.compression_percentage = Decimal(
                str(round(
                    self.saved_size_bytes /
                    self.original_size_bytes * 100,
                    2
                ))
            )

        super().save(*args, **kwargs)
