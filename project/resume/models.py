from django.db import models
from django.core.validators import FileExtensionValidator

# Create your models here.
class Login(models.Model):
    email =models.EmailField(unique=True)
    password = models.CharField(max_length=8)
    usertype = models.CharField(max_length=100)
    STATUS_CHOICES = (
        ('0', 'Pending'),
        ('1', 'Accepted'),
        ('2', 'Rejected'),
    )
    status = models.IntegerField(choices=STATUS_CHOICES,default=0) 
class Candidate(models.Model):
    name=models.CharField(max_length=100)
    age=models.CharField(max_length=2)
    gender=models.CharField(max_length=10)
    contactno=models.CharField(max_length=10)
    qualification=models.CharField(max_length=100)
    dob = models.DateField(null=True, blank=True)
    loginid=models.OneToOneField(Login,on_delete=models.CASCADE,related_name='candidate')
class Company(models.Model):
    business_category=models.CharField(max_length=100)
    business_name=models.CharField(max_length=100)
    registration_id=models.CharField(max_length=100, unique=True,null=True,blank=True)
    address=models.CharField(max_length=100)
    state=models.CharField(max_length=100)
    district=models.CharField(max_length=100)   
    city=models.CharField(max_length=100)   
    contactno=models.CharField(max_length=10)
    loginid=models.OneToOneField(Login,on_delete=models.CASCADE,related_name='company')
class Experts(models.Model):
    name=models.CharField(max_length=100)
    gender=models.CharField(max_length=10)
    age=models.CharField(max_length=2)
    field=models.CharField(max_length=100)
    experience=models.CharField(max_length=2)
    contactno=models.CharField(max_length=10)
    companies_worked=models.TextField(null=True, blank=True)
    loginid=models.OneToOneField(Login,on_delete=models.CASCADE,related_name='experts')

    
class Vacancy(models.Model):
    job_category=models.CharField(max_length=100)
    job_name=models.CharField(max_length=100)
    no_of_vacancy = models.PositiveIntegerField(default=1)  # ✅ New field

    job_description=models.TextField()
    created_at=models.DateField(auto_now_add=True)
    lastdate=models.DateField()
    loginid=models.ForeignKey(Login,on_delete=models.CASCADE)
class Apply(models.Model):
    resume=models.FileField(upload_to='documents/')
    loginid=models.ForeignKey(Login,on_delete=models.CASCADE)
    vacancyid=models.ForeignKey(Vacancy,on_delete=models.CASCADE)
    applied_date = models.DateField(auto_now_add=True)
    STATUS_CHOICES = (
        ('0', 'Pending'),
        ('1', 'Accepted'),
        ('2', 'Rejected'),
    )
    status = models.IntegerField(choices=STATUS_CHOICES, default=0)
    exam_attended = models.BooleanField(default=False)
    exam_score = models.IntegerField(null=True, blank=True)
    questions_submitted = models.BooleanField(default=False) 

    EXAM_SELECTION_CHOICES = (
        (0, 'Pending'),
        (1, 'Selected'),
        (2, 'Rejected'),
    )
    exam_selection_status = models.IntegerField(choices=EXAM_SELECTION_CHOICES, default=0)  

class InterviewSchedule(models.Model):
    interview_date=models.DateField()
    interview_time=models.TimeField()
    interview_descr=models.CharField(max_length=500)
    currdate= models.DateField(auto_now_add=True)
    loginid=models.ForeignKey(Login,on_delete=models.CASCADE)
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Selected', 'Selected'),
        ('Rejected', 'Rejected'),
    )
    interview_result_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    applyid = models.ForeignKey(Apply, on_delete=models.CASCADE,null=True, blank=True) 
class Complaints(models.Model):
    subject=models.CharField(max_length=100)
    complaint=models.CharField(max_length=1000)
    currdate= models.DateField(auto_now_add=True)
    reply = models.TextField(null=True, blank=True)
    loginid=models.ForeignKey(Login,on_delete=models.CASCADE)
class Sendmessage(models.Model):
    message=models.TextField()
    senderid=models.ForeignKey(Login, on_delete=models.CASCADE, related_name='sent_messages')
    receiverid=models.ForeignKey(Login, on_delete=models.CASCADE, related_name='received_messages')
    datetime=models.DateTimeField(auto_now_add=True)
    is_read=models.BooleanField(default=False)
class ExamSchedule(models.Model):
    job=models.ForeignKey(Vacancy,on_delete=models.CASCADE)
    exam_date=models.DateField()
    exam_time=models.TimeField()

# class Appointment(models.Model):
#     date=models.DateField()
#     time=models.TimeField()
#     STATUS_CHOICES = (
#         ('0', 'Pending'),
#         ('1', 'Accepted'),
#         ('2', 'Rejected'),
#     )
#     status=models.IntegerField(choices=STATUS_CHOICES, default=0)
#     expert=models.ForeignKey(Experts, on_delete=models.CASCADE)
#     loginid=models.ForeignKey(Login,on_delete=models.CASCADE)
#     currdate= models.DateField(auto_now_add=True)
    

class Booking(models.Model):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='candidate_bookings')
    expert = models.ForeignKey(Experts, on_delete=models.CASCADE, related_name='expert_bookings')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    url = models.URLField(blank=True)
#     status = models.CharField(
#        max_length=20,
#        choices=[('Pending', 'Pending'), ('Completed', 'Completed')],
#        default='Pending'
# )

    def __str__(self):
        return f"Booking: {self.candidate.username} with {self.expert.username} on {self.date} at {self.time_slot}"

class ExpertAvailability(models.Model):
    expert = models.ForeignKey(Experts, on_delete=models.CASCADE)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.expert.name} - {self.date} {self.start_time} to {self.end_time}"

    class Meta:
        unique_together = ('expert', 'date', 'start_time', 'end_time')

class Tips(models.Model):
    TIP_CATEGORIES = [
        (1, 'Interview Tips'),
        (2, 'Resume Tips'),
        (3, 'Job Search Tips'),
        (4, 'Career Growth Tips'),
        (5, 'Aptitude Preparation'),
        (6, 'Technical Round Tips'),
        (8, 'Group Discussion Tips'),
        (9, 'Soft Skills Tips'),
        (10, 'Workplace Etiquette'),
    ]
    tip_category = models.IntegerField(choices=TIP_CATEGORIES)
    description = models.TextField()
    created_at = models.DateField(auto_now_add=True)
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)




   
class CV(models.Model):
    user = models.ForeignKey(Candidate, on_delete=models.CASCADE)  # Tied to a registered user
    full_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    github = models.URLField(blank=True, null=True)
    portfolio = models.URLField(blank=True, null=True)
    
    professional_summary = models.TextField(blank=True, null=True)  # Short summary

    skills = models.JSONField(default=list)  # List of skills
    certifications = models.JSONField(default=list)  # List of certifications

    languages = models.JSONField(default=list)  # Example: ["English", "Spanish"]

    date_created = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name} - {self.email}"

class WorkExperience(models.Model):
    resume = models.ForeignKey(CV, on_delete=models.CASCADE, related_name="work_experiences")
    company = models.CharField(max_length=255,blank=True, null=True)
    job_title = models.CharField(max_length=255,blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)  # Null if currently working
    end_date = models.DateField(blank=True, null=True)  # Null if currently working
    description = models.TextField(blank=True, null=True)  # Responsibilities & achievements

    def __str__(self):
        return f"{self.job_title} at {self.company}"

class Education(models.Model):
    resume = models.ForeignKey(CV, on_delete=models.CASCADE, related_name="resume_educations")
    institution = models.CharField(max_length=255)
    degree = models.CharField(max_length=255)
    field_of_study = models.CharField(max_length=255, blank=True, null=True)
    start_year = models.IntegerField()
    end_year = models.IntegerField(blank=True, null=True)  # Null if ongoing

    def __str__(self):
        return f"{self.degree} from {self.institution}"

class Project(models.Model):
    resume = models.ForeignKey(CV, on_delete=models.CASCADE, related_name="resume_projects")
    title = models.CharField(max_length=255)
    description = models.TextField()
    technologies_used = models.JSONField(default=list)  # Example: ["Python", "Django", "React"]
    project_link = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.title

class Certification(models.Model):
    resume = models.ForeignKey(CV, on_delete=models.CASCADE, related_name="resume_certifications")
    name = models.CharField(max_length=255)
    issuing_organization = models.CharField(max_length=255)
    issue_date = models.DateField()
    expiration_date = models.DateField(blank=True, null=True)
    credential_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.issuing_organization}"

class Language(models.Model):
    resume = models.ForeignKey(CV, on_delete=models.CASCADE, related_name="resume_languages")
    name = models.CharField(max_length=50)
    proficiency = models.CharField(max_length=20, choices=[
        ("Basic", "Basic"),
        ("Intermediate", "Intermediate"),
        ("Advanced", "Advanced"),
        ("Fluent", "Fluent"),
    ])

    def __str__(self):
        return f"{self.name} ({self.proficiency})"

class UploadResume(models.Model):
    file = models.FileField(upload_to='resumes/', validators=[FileExtensionValidator(allowed_extensions=['pdf', 'docx'])])
    uploaded_at = models.DateTimeField(auto_now_add=True)
    parsed_data = models.JSONField(null=True, blank=True) 

class InterviewQuestion(models.Model):
    apply = models.ForeignKey(Apply, on_delete=models.CASCADE)
    skill = models.CharField(max_length=255)
    question_text = models.TextField()
    choice_a = models.TextField(null=True, blank=True)
    choice_b = models.TextField(null=True, blank=True)
    choice_c = models.TextField(null=True, blank=True)
    choice_d = models.TextField(null=True, blank=True)
    correct_answer = models.CharField(max_length=1, null=True, blank=True)

    class Meta:
        unique_together = ('apply', 'skill', 'question_text')
        
    def __str__(self):
        return f"{self.skill} - {self.question_text[:50]}"
    
class InterviewResponse(models.Model):
    user = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    apply = models.ForeignKey(Apply, on_delete=models.CASCADE)
    question = models.ForeignKey(InterviewQuestion, on_delete=models.CASCADE)
    selected_answer = models.CharField(max_length=1)  # A/B/C/D

    class Meta:
        unique_together = ('user', 'apply', 'question')