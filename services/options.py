from __future__ import annotations

from services.i18n import tr


INDUSTRIES = [
    ("food", "Food & Restaurants", "مطاعم وأغذية"),
    ("beauty", "Beauty & Skincare", "تجميل وعناية بالبشرة"),
    ("fashion", "Fashion & Apparel", "ملابس وأزياء"),
    ("technology", "Technology", "تكنولوجيا"),
    ("healthcare", "Healthcare", "طب وصحة"),
    ("education", "Education", "تعليم"),
    ("real_estate", "Real Estate", "عقارات"),
    ("automotive", "Automotive", "سيارات"),
    ("jewelry", "Jewelry", "مجوهرات"),
    ("children", "Children", "أطفال"),
    ("sports", "Sports", "رياضة"),
    ("finance", "Financial Services", "خدمات مالية"),
    ("other", "Other", "أخرى"),
]

DESIGN_TYPES = [
    ("instagram_post", "Instagram Post", "منشور إنستغرام"),
    ("instagram_story", "Instagram Story", "ستوري إنستغرام"),
    ("facebook_post", "Facebook Post", "منشور فيسبوك"),
    ("website_banner", "Website Banner", "بانر موقع إلكتروني"),
    ("youtube_thumbnail", "YouTube Thumbnail", "صورة مصغرة ليوتيوب"),
    ("advertisement", "Advertisement", "إعلان"),
    ("presentation_cover", "Presentation Cover", "غلاف عرض تقديمي"),
    ("brochure", "Brochure", "بروشور"),
    ("other", "Other", "أخرى"),
]

VISUAL_STYLES = [
    ("minimal", "Minimal", "بسيط"),
    ("luxury", "Luxury", "فاخر"),
    ("modern", "Modern", "حديث"),
    ("futuristic", "Futuristic", "مستقبلي"),
    ("corporate", "Corporate", "مؤسسي"),
    ("playful", "Playful", "مرح"),
    ("elegant", "Elegant", "أنيق"),
    ("medical", "Medical", "طبي"),
    ("tech", "Tech", "تقني"),
    ("natural", "Natural", "طبيعي"),
    ("dramatic", "Dramatic", "درامي"),
    ("abstract", "Abstract", "تجريدي"),
]

BRAND_PERSONALITIES = [
    ("luxury", "Luxury", "فاخر"),
    ("modern", "Modern", "حديث"),
    ("minimal", "Minimal", "بسيط"),
    ("playful", "Playful", "مرح"),
    ("professional", "Professional", "احترافي"),
    ("medical", "Medical", "طبي"),
    ("technical", "Technical", "تقني"),
    ("feminine", "Feminine", "أنثوي"),
    ("bold", "Bold", "جريء"),
    ("calm", "Calm", "هادئ"),
    ("natural", "Natural", "طبيعي"),
    ("futuristic", "Futuristic", "مستقبلي"),
]

TEXT_POSITIONS = [
    ("center", "Center", "وسط التصميم"),
    ("right", "Right side", "الجهة اليمنى"),
    ("left", "Left side", "الجهة اليسرى"),
    ("top", "Top", "أعلى التصميم"),
    ("bottom", "Bottom", "أسفل التصميم"),
    ("flexible", "Flexible / no fixed area", "بدون مساحة محددة"),
]

ASPECT_RATIOS = ["1:1", "4:5", "5:4", "9:16", "16:9", "3:4", "4:3", "2:3", "3:2"]


def keys(options):
    return [item[0] for item in options]


def label_for(options, value: str) -> str:
    for key, english, arabic in options:
        if key == value:
            return tr(english, arabic)
    return value or tr("Not specified", "غير محدد")


def normalize_value(options, value: str, default: str | None = None) -> str:
    """Map legacy Arabic/English labels to stable keys without losing unknown values."""
    if not value:
        return default or options[0][0]

    lowered = value.strip().lower()
    for key, english, arabic in options:
        if lowered in {key.lower(), english.lower(), arabic.lower()}:
            return key
    return value


def form_options(options, current_value: str | None = None):
    values = keys(options)
    if current_value and current_value not in values:
        values = [current_value, *values]
    return values


def personality_labels(values: list[str]) -> list[str]:
    return [label_for(BRAND_PERSONALITIES, value) for value in values]
