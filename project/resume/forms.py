from django import forms
from django.utils import timezone

from.models import *
class UserForm(forms.ModelForm):
       gender_choices=[('male','Male'),('female','Female'),('others','Others')]
       gender=forms.ChoiceField(choices=gender_choices)
       class Meta:
        model=Candidate
        fields=['name','dob','qualification','gender','contactno']
        widgets= {
            'dob': forms.DateInput(attrs={'type': 'date'}),
            'qualification': forms.TextInput(attrs={'placeholder': 'Enter your qualification'}),
        }
class LoginForm(forms.ModelForm):
       password=forms.CharField(widget=forms.PasswordInput())
       class Meta:
        model=Login
        fields=['email','password'] 


class CompanyForm(forms.ModelForm):
       class Meta:
        model=Company
        fields=['business_category','business_name','registration_id','address','state','district','city','contactno']
    
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2, 'cols': 40}),

            'registration_id': forms.TextInput(attrs={'placeholder': 'Enter the valid registration ID of the company'}),
        
        }                                                                                               
class LoginForm1(forms.Form):
       email=forms.EmailField(max_length=100)
       password=forms.CharField(widget=forms.PasswordInput()) 


# class CandidateForm(forms.ModelForm):
#     class Meta:
#         model = Candidate
#         fields = ['name', 'age', 'gender', 'contactno']



class ExpertForm(forms.ModelForm):
    gender_choices=[('male','Male'),('female','Female'),('others','Others')]
    gender=forms.ChoiceField(choices=gender_choices)
    class Meta:
        model=Experts
        
        fields=['name','gender','age','field','experience','contactno','companies_worked']
        
class EmailForm(forms.ModelForm):
    class Meta:
        model = Login
        fields = ['email'] 


    
class CompanyEdit(forms.ModelForm):
       class Meta:                               
              model=Company
              fields=['business_category','business_name','address','state','district','city','contactno']
class VacancyForm(forms.ModelForm):
    class Meta:
        model = Vacancy
        fields = ['job_name', 'job_category', 'no_of_vacancy','job_description', 'lastdate']
        widgets = {
            'lastdate': forms.DateInput(attrs={'type': 'date'}),
            'no_of_vacancy': forms.NumberInput(attrs={
                     'class': 'form-control',
                     'min': '1',
                     'placeholder': 'Enter number of openings'})

        }
    def clean_no_of_vacancy(self):
        value = self.cleaned_data.get('no_of_vacancy')
        if value is None or value < 1:
            raise forms.ValidationError("Enter at least 1 vacancy.")
        return value

    def clean_lastdate(self):
        lastdate = self.cleaned_data['lastdate']
        if lastdate <= timezone.now().date():
            raise forms.ValidationError("Add a future date")
        return lastdate
class ApplyForm(forms.ModelForm):
       class Meta:
              model=Apply
              fields=['resume']
from django import forms
from .models import InterviewSchedule

class InterviewForm(forms.ModelForm):
    class Meta:
        model = InterviewSchedule
        fields = ['interview_date', 'interview_time', 'interview_descr']
        widgets = {
            'interview_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'interview_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'interview_descr': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter interview details...'
            }),
        }


class ComplaintForm(forms.ModelForm):
       class Meta:
              model=Complaints
              fields=['subject','complaint']
class ExamScheduleForm(forms.ModelForm):
       class Meta:
              model=ExamSchedule
              fields=['exam_date','exam_time']
              widgets = {
                 'exam_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
                 'exam_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        }

# class AppointmentForm(forms.ModelForm):
#        class Meta:
#               model=Appointment
#               fields=['date','time']
#               widgets = {
#                  'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
#                  'time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
#         }

class BookingForm(forms.Form):
    slot = forms.ModelChoiceField(
        queryset=ExpertAvailability.objects.none(),
        label="Available Time Slots",
        empty_label="Select a time slot"
    )

    def __init__(self, *args, **kwargs):
        expert = kwargs.pop('expert', None)
        super(BookingForm, self).__init__(*args, **kwargs)
        if expert:
            self.fields['slot'].queryset = ExpertAvailability.objects.filter(
                expert=expert,
                is_booked=False
            ).order_by('date', 'time_slot')
            
class ExpertAvailabilityForm(forms.ModelForm):
    class Meta:
        model = ExpertAvailability
        fields = ['date', 'start_time', 'end_time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        }

class TipsForm(forms.ModelForm):
    class Meta:
        model = Tips
        fields = ['tip_category','description']
        widgets = {

            'tip_category': forms.Select(attrs={'id': 'id_tip_category', 'style': 'display:none'}),
        
            'description': forms.Textarea(attrs={'rows': 4, 'cols': 40}),
        }

class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={'class': 'form-control'}))
    phone_number = forms.CharField(label="Phone Number", widget=forms.TextInput(attrs={'class': 'form-control'}))

class ResetPasswordForm(forms.Form):
    new_password = forms.CharField(label="New Password", widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    confirm_password = forms.CharField(label="Confirm Password", widget=forms.PasswordInput(attrs={'class': 'form-control'}))




from django import forms
from .models import CV

class ResumeForm(forms.ModelForm):
    # Override widget display to allow comma-separated text input
     skills = forms.CharField(
        required=False,
       widget=forms.Textarea(attrs={"rows": 2, "placeholder": "Python, Java, React, SQL, Communication, Teamwork"})
    )
     certifications = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 2, "placeholder": "AWS Certified, Google Analytics, etc."})
    )
     languages = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 2, "placeholder": "English (Fluent), Hindi (Native), French (Basic)"})
    )

     class Meta:
        model = CV
        fields = [
            "full_name", "email", "phone", "address", "linkedin", "github", "portfolio",
            "professional_summary", "skills", "certifications", "languages"
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "John Doe"}),
            "email": forms.EmailInput(attrs={"placeholder": "john@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+91 9876543210"}),
            "address": forms.TextInput(attrs={"placeholder": "Your address here"}),
            "linkedin": forms.URLInput(attrs={"placeholder": "https://linkedin.com/in/username"}),
            "github": forms.URLInput(attrs={"placeholder": "https://github.com/username"}),
            "portfolio": forms.URLInput(attrs={"placeholder": "https://yourportfolio.com"}),
            "professional_summary": forms.Textarea(attrs={"rows": 3, "placeholder": "Briefly describe your background, experience, and goals"}),
        }

    # Clean methods to parse input strings into lists
     def clean_skills(self):
        skills_str = self.cleaned_data.get("skills", "")
        return [skill.strip() for skill in skills_str.split(",") if skill.strip()]

     def clean_certifications(self):
        certs_str = self.cleaned_data.get("certifications", "")
        return [cert.strip() for cert in certs_str.split(",") if cert.strip()]

     def clean_languages(self):
        lang_str = self.cleaned_data.get("languages", "")
        return [lang.strip() for lang in lang_str.split(",") if lang.strip()]


class WorkExperienceForm(forms.ModelForm):
    class Meta:
        model = WorkExperience
        fields = ["company", "job_title", "start_date", "end_date", "description"]
        widgets = {
            "company": forms.TextInput(attrs={"placeholder": "ABC Technologies"}),
            "job_title": forms.TextInput(attrs={"placeholder": "Software Developer"}),
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Describe your responsibilities and achievements"}),
        }


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ["institution", "degree", "field_of_study", "start_year", "end_year"]
        widgets = {
            "institution": forms.TextInput(attrs={"placeholder": "XYZ University"}),
            "degree": forms.TextInput(attrs={"placeholder": "Bachelor of Technology"}),
            "field_of_study": forms.TextInput(attrs={"placeholder": "Computer Science"}),
            "start_year": forms.NumberInput(attrs={"placeholder": "2018"}),
            "end_year": forms.NumberInput(attrs={"placeholder": "2022"}),
        }


class ProjectForm(forms.ModelForm):
    technologies_used = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 2, "placeholder": "Python, Java, React, SQL"})
    )
    class Meta:
        model = Project
        fields = ["title", "description", "technologies_used", "project_link"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Smart Farming IoT System"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Project description and what you worked on"}),
            "technologies_used": forms.Textarea(attrs={"rows": 2, "placeholder": "Python, Raspberry Pi, Sensors"}),
            "project_link": forms.URLInput(attrs={"placeholder": "https://github.com/username/project"}),
        }
    def clean_technologies_used(self):
        certs_str = self.cleaned_data.get("technologies_used", "")
        return [cert.strip() for cert in certs_str.split(",") if cert.strip()]


class CertificationForm(forms.ModelForm):
    class Meta:
        model = Certification
        fields = ["name", "issuing_organization", "issue_date", "expiration_date", "credential_url"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "AWS Certified Solutions Architect"}),
            "issuing_organization": forms.TextInput(attrs={"placeholder": "Amazon Web Services"}),
            "issue_date": forms.DateInput(attrs={"type": "date"}),
            "expiration_date": forms.DateInput(attrs={"type": "date"}),
            "credential_url": forms.URLInput(attrs={"placeholder": "https://certificationlink.com"}),
        }


class LanguageForm(forms.ModelForm):
    class Meta:
        model = Language
        fields = ["name", "proficiency"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Spanish"}),
            "proficiency": forms.TextInput(attrs={"placeholder": "Fluent / Intermediate / Beginner"}),
        }


class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = UploadResume
        fields = ['file']
        labels = {
            'file': 'Upload Resume (PDF or DOCX)',
        }
        widgets = {
            'file': forms.ClearableFileInput(attrs={'accept': '.pdf,.docx'})
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            if not file.name.endswith(('.pdf', '.docx')):
                raise forms.ValidationError("Only PDF and DOCX files are allowed.")
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError("File size should not exceed 5MB.")
        return file
