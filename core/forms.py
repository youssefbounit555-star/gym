from decimal import Decimal

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.forms import inlineformset_factory

from .models import (
    BodyScan,
    BodyMeasurement,
    Comment,
    CommunityPost,
    DailyReadiness,
    FoodScan,
    Goal,
    Meal,
    MealItem,
    PersonalRecord,
    Profile,
    SleepLog,
    WaterLog,
    WorkoutLog,
)


class SignUpForm(UserCreationForm):
    email = forms.EmailField(label="البريد الإلكتروني")
    first_name = forms.CharField(label="الاسم", max_length=80)

    class Meta:
        model = User
        fields = ("username", "first_name", "email", "password1", "password2")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = (
            "full_name",
            "age",
            "gender",
            "height_cm",
            "weight_kg",
            "body_fat",
            "body_type",
            "experience_level",
            "goal",
            "daily_activity",
            "injuries",
            "food_allergies",
            "equipment_available",
            "avatar",
        )

    def clean_goal(self):
        goal = self.cleaned_data["goal"].strip()
        localized_defaults = {
            "Fat loss and muscle gain": "خسارة الدهون وبناء العضلات",
            "Perte de graisse et prise de muscle": "خسارة الدهون وبناء العضلات",
        }
        return localized_defaults.get(goal, goal)


class MealForm(forms.ModelForm):
    class Meta:
        model = Meal
        fields = ("name", "meal_type", "date", "notes")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}


class MealItemForm(forms.ModelForm):
    class Meta:
        model = MealItem
        fields = ("food", "quantity", "unit")
        labels = {"food": "الطعام", "quantity": "الكمية", "unit": "الوحدة"}
        widgets = {
            "quantity": forms.NumberInput(attrs={"min": "0.01", "step": "0.01"}),
        }

    def has_changed(self):
        if self.is_bound and not self.data.get(self.add_prefix("food")):
            return False
        return super().has_changed()


MealItemFormSet = inlineformset_factory(
    Meal,
    MealItem,
    form=MealItemForm,
    extra=4,
    min_num=1,
    validate_min=True,
    can_delete=False,
)


class FoodScanImageForm(forms.Form):
    image = forms.ImageField(
        label="صورة الوجبة",
        widget=forms.FileInput(attrs={"accept": "image/*", "capture": "environment"}),
    )

    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > 8 * 1024 * 1024:
            raise forms.ValidationError("حجم الصورة يجب ألا يتجاوز 8MB.")
        if image.content_type not in {"image/jpeg", "image/png", "image/webp"}:
            raise forms.ValidationError("استخدم صورة JPEG أو PNG أو WebP.")
        return image


class FoodScanResultForm(forms.ModelForm):
    class Meta:
        model = FoodScan
        fields = (
            "detected_foods",
            "calories",
            "protein",
            "carbs",
            "fat",
            "sugar",
            "fiber",
            "sodium_mg",
            "accuracy",
            "quantity",
        )
        labels = {
            "detected_foods": "الأطعمة",
            "calories": "السعرات",
            "protein": "البروتين",
            "carbs": "الكارب",
            "fat": "الدهون",
            "sugar": "السكر",
            "fiber": "الألياف",
            "sodium_mg": "الصوديوم",
            "accuracy": "دقة التحليل",
            "quantity": "الكمية",
        }

    def clean(self):
        cleaned = super().clean()
        if not self.instance or not self.instance.pk:
            return cleaned
        old_quantity = Decimal(self.instance.quantity or 1)
        new_quantity = Decimal(cleaned.get("quantity") or old_quantity)
        if old_quantity <= 0 or new_quantity == old_quantity:
            return cleaned
        ratio = new_quantity / old_quantity
        for field in ("calories", "protein", "carbs", "fat", "sugar", "fiber", "sodium_mg"):
            original = getattr(self.instance, field)
            submitted = cleaned.get(field)
            if submitted == original:
                value = Decimal(original) * ratio
                cleaned[field] = round(value) if field in {"calories", "sodium_mg"} else value.quantize(Decimal("0.1"))
        return cleaned


class WorkoutLogForm(forms.ModelForm):
    class Meta:
        model = WorkoutLog
        fields = ("exercise", "date", "sets", "reps", "weight_kg", "notes")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}
        labels = {
            "exercise": "التمرين",
            "date": "التاريخ",
            "sets": "المجموعات",
            "reps": "التكرارات",
            "weight_kg": "الوزن (كغ)",
            "notes": "ملاحظات",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["exercise"].required = True
        self.fields["exercise"].empty_label = "اختر تمرينًا من القائمة"
        self.fields["exercise"].queryset = self.fields["exercise"].queryset.order_by("target_muscles", "name")


class WaterLogForm(forms.ModelForm):
    class Meta:
        model = WaterLog
        fields = ("date", "amount_ml")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}


class SleepLogForm(forms.ModelForm):
    class Meta:
        model = SleepLog
        fields = ("date", "hours", "quality", "bedtime", "wake_time")
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "bedtime": forms.TimeInput(attrs={"type": "time"}),
            "wake_time": forms.TimeInput(attrs={"type": "time"}),
        }


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ("goal_type", "target_value", "current_value", "deadline")
        widgets = {"deadline": forms.DateInput(attrs={"type": "date"})}


class BodyMeasurementForm(forms.ModelForm):
    class Meta:
        model = BodyMeasurement
        fields = ("date", "weight_kg", "body_fat", "chest_cm", "waist_cm", "arm_cm", "thigh_cm")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}


class BodyScanForm(forms.ModelForm):
    class Meta:
        model = BodyScan
        fields = ("image",)
        labels = {"image": "صورة أمامية واضحة للجسم"}
        widgets = {
            "image": forms.FileInput(
                attrs={"accept": "image/*", "capture": "environment", "data-body-scan-input": ""}
            )
        }


    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > 10 * 1024 * 1024:
            raise forms.ValidationError("حجم الصورة يجب ألا يتجاوز 10MB.")
        if image.content_type not in {"image/jpeg", "image/png", "image/webp"}:
            raise forms.ValidationError("استخدم صورة JPEG أو PNG أو WebP.")
        return image


class DailyReadinessForm(forms.ModelForm):
    rating_choices = [(1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5")]

    class Meta:
        model = DailyReadiness
        fields = ("sleep_hours", "sleep_quality", "fatigue", "soreness", "mood", "pain_areas")
        labels = {
            "sleep_hours": "ساعات النوم",
            "sleep_quality": "جودة النوم",
            "fatigue": "التعب",
            "soreness": "إجهاد العضلات",
            "mood": "المزاج",
            "pain_areas": "مكان الألم إن وجد",
        }
        widgets = {
            "sleep_hours": forms.NumberInput(attrs={"min": 0, "max": 24, "step": "0.5"}),
            "sleep_quality": forms.Select(choices=[(1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5")]),
            "fatigue": forms.Select(choices=[(1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5")]),
            "soreness": forms.Select(choices=[(1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5")]),
            "mood": forms.Select(choices=[(1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5")]),
            "pain_areas": forms.TextInput(attrs={"placeholder": "مثال: الكتف الأيمن"}),
        }


class CoachMessageForm(forms.Form):
    prompt = forms.CharField(
        label="رسالتك",
        max_length=1000,
        widget=forms.Textarea(
            attrs={
                "rows": 3,
                "placeholder": "اسأل عن أدائك، برنامجك، التغذية أو سبب توقف التقدم...",
                "data-i18n-placeholder": "coach_prompt_placeholder",
            }
        ),
    )


class CommunityPostForm(forms.ModelForm):
    class Meta:
        model = CommunityPost
        fields = ("image", "caption")


class CommentForm(forms.ModelForm):
    """نموذج تعليق مدمج مع المنشورات في Community."""

    class Meta:
        model = Comment
        fields = ("text",)
        widgets = {
            "text": forms.TextInput(attrs={"placeholder": "اكتب تعليقاً..."}),
        }


class PersonalRecordForm(forms.ModelForm):
    """نموذج إضافة رقم قياسي يدوياً."""

    class Meta:
        model = PersonalRecord
        fields = ("exercise", "record_type", "weight_kg", "reps", "achieved_at")
        widgets = {"achieved_at": forms.DateInput(attrs={"type": "date"})}
        labels = {
            "exercise": "التمرين",
            "record_type": "نوع الرقم",
            "weight_kg": "الوزن (كغ)",
            "reps": "التكرارات",
            "achieved_at": "تاريخ الإنجاز",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["exercise"].required = True
        self.fields["exercise"].empty_label = "اختر تمرينًا"
        self.fields["exercise"].queryset = self.fields["exercise"].queryset.order_by("name")
