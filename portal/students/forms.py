from datetime import date

from django import forms

from .countries import CHOICES as COUNTRIES
from .models import DOC_KINDS, EDUCATION_LEVELS, EMPLOYMENT, GOALS, Student

MIN_AGE = 17
DEVICES = [("", "Choose…"), ("phone", "Phone only"), ("laptop", "Laptop or desktop"), ("both", "Both"), ("shared", "Shared or café computer")]
HOURS = [("", "Choose…"), ("2", "About 2 hours"), ("5", "About 5 hours"), ("10", "About 10 hours"), ("15", "15 hours or more")]
GENDERS = [("", "Prefer not to say"), ("Female", "Female"), ("Male", "Male"), ("Other", "Another identity")]
HEARD = [("", "Choose…"), ("friend", "A friend or family"), ("social", "Social media"), ("school", "School or university"),
         ("work", "Work"), ("search", "Search engine"), ("event", "An event"), ("other", "Other")]


class OnboardingForm(forms.ModelForm):
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}), help_text=f"You must be {MIN_AGE} or older.")
    hours_per_week = forms.TypedChoiceField(choices=HOURS, coerce=int, label="Time you can give each week")
    device = forms.ChoiceField(choices=DEVICES, label="What will you study on?")
    heard_from = forms.ChoiceField(choices=HEARD, required=False, label="How did you hear about LIL?")
    country = forms.ChoiceField(choices=COUNTRIES, label="Country you live in")
    gender = forms.ChoiceField(choices=GENDERS, required=False, label="Gender (optional)")
    education_level = forms.ChoiceField(choices=[("", "Choose…")] + EDUCATION_LEVELS, label="Highest education completed")
    employment = forms.ChoiceField(choices=[("", "Choose…")] + EMPLOYMENT, label="What do you do now?")
    goal = forms.ChoiceField(choices=[("", "Choose…")] + GOALS, label="Your main goal")
    accept_terms = forms.BooleanField(label="I accept the LIL learner terms")
    accept_privacy = forms.BooleanField(label="I have read the privacy notice")

    class Meta:
        model = Student
        fields = ["first_name", "middle_name", "last_name", "preferred_name", "date_of_birth", "gender", "phone",
                  "country", "city", "education_level", "institution", "employment", "goal", "interests",
                  "hours_per_week", "device", "heard_from", "news_opt_in"]
        labels = {
            "first_name": "First name (as on your documents)",
            "middle_name": "Middle name(s)",
            "last_name": "Last name / surname",
            "preferred_name": "Name you like to be called",
            "gender": "Gender (optional)",
            "phone": "Phone or WhatsApp (optional)",
            "institution": "School or institution (optional)",
            "interests": "What are you interested in? (optional)",
            "news_opt_in": "Send me occasional news about new courses (optional)",
        }
        widgets = {"interests": forms.TextInput(attrs={"placeholder": "e.g. cybersecurity, data, AI, office work"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "country", "city"):
            self.fields[name].required = True
        if not self.initial.get("country"):
            self.initial["country"] = "Sierra Leone"
        self.fields["phone"].widget.attrs.update({"type": "tel", "inputmode": "tel", "autocomplete": "tel"})
        for name, ac in (("first_name", "given-name"), ("middle_name", "additional-name"), ("last_name", "family-name"),
                         ("preferred_name", "nickname"), ("city", "address-level2"), ("country", "country-name")):
            self.fields[name].widget.attrs["autocomplete"] = ac
        self.fields["date_of_birth"].widget.attrs["autocomplete"] = "bday"

    def clean_date_of_birth(self):
        d = self.cleaned_data["date_of_birth"]
        t = date.today()
        age = t.year - d.year - ((t.month, t.day) < (d.month, d.day))
        if age < MIN_AGE:
            raise forms.ValidationError(f"LIL courses are for people aged {MIN_AGE} and over.")
        if age > 110:
            raise forms.ValidationError("Please check the year.")
        return d

    def clean_phone(self):
        p = self.cleaned_data.get("phone", "").strip()
        if p and not all(ch.isdigit() or ch in "+ -()" for ch in p):
            raise forms.ValidationError("Use digits, spaces and + only.")
        return p


class ProfileForm(OnboardingForm):
    """Same fields after onboarding; the consents are already recorded."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        del self.fields["accept_terms"]
        del self.fields["accept_privacy"]
        self.fields["date_of_birth"].disabled = True


class DocumentForm(forms.Form):
    kind = forms.ChoiceField(choices=DOC_KINDS, label="Type of document")
    title = forms.CharField(max_length=120, label="Title", help_text="e.g. WASSCE 2021 results, BSc Computer Science")
    issuer = forms.CharField(max_length=160, required=False, label="Issued by (optional)")
    year = forms.IntegerField(min_value=1950, max_value=date.today().year, required=False, label="Year (optional)")
    file = forms.FileField(label="File (PDF, JPG or PNG, up to 10 MB)")


class HelpThreadForm(forms.Form):
    subject = forms.CharField(max_length=160, label="What do you need help with?")
    course_id = forms.ChoiceField(required=False, label="Which course? (optional)")
    body = forms.CharField(widget=forms.Textarea(attrs={"rows": 6}), label="Describe your question",
                           help_text="Share what you tried and where you got stuck. Don't include passwords.")

    def __init__(self, *args, course_choices=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["course_id"].choices = [("", "General / not course-specific")] + list(course_choices)


class HelpReplyForm(forms.Form):
    body = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), label="Add a reply")
