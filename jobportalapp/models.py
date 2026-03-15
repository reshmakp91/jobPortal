from django.db import models
from django.contrib.auth.models import AbstractUser

COMPANY_CATEGORIES = [
    ("STARTUP", "Startup"),
    ("PRIVATE", "Private Limited Company"),
    ("PUBLIC", "Public Limited Company"),
    ("GOVERNMENT", "Government Organization"),
    ("NGO", "Non-Governmental Organization (NGO)"),
    ("EDUCATIONAL", "Educational Institution"),
    ("OTHER", "Other"),
]

BUSINESS_DOMAINS = [
    ("IT", "IT / Software"),
    ("EDUCATION", "Education / Training"),
    ("SERVICE", "Service Provider"),
    ("HEALTHCARE", "Healthcare"),
    ("MANUFACTURING", "Manufacturing"),
    ("ECOMMERCE", "E-commerce"),
    ("FINTECH", "Finance / FinTech"),
    ("AGRICULTURE", "Agriculture / AgriTech"),
    ("MEDIA", "Media / Content / Publishing"),
    ("CONSULTING", "Consulting"),
    ("REAL_ESTATE", "Real Estate"),
    ("TRANSPORT", "Transport / Logistics"),
    ("RETAIL", "Retail / FMCG"),
    ("OTHER", "Other"),
]

EMPLOYMENT_TYPES = [
    ("FT", "Full-time"),
    ("PT", "Part-time"),
    ("CT", "Contract"),
    ("IN", "Internship"),
    ("FR", "Freelance"),
]


WORK_MODE_CHOICES = [
    ('remote', 'Remote'),
    ('onsite', 'On-site'),
    ('hybrid', 'Hybrid'),
    ('any', 'All jobs'),
]

GENDER_CHOICES = [
    ('M', 'Male'),
    ('F', 'Female'),
    ('O', 'Other'),
]

EXPERIENCE_CHOICES = [
    ('Fresher', 'Fresher'),
    ('Experienced', 'Experienced'),
]

COURSE_TYPE = [
    ('Full‑time',  'Full‑time'),
    ('Part‑time',  'Part‑time'),
    ('Distance',   'Distance / Online'),
]

GRADING_SCALE = [
    ('%',     'Percentage'),
    ('CGPA',  'CGPA (10‑pt)'),
    ('GPA',   'GPA (4‑pt)'),
]

class CustomUser(AbstractUser):
    
    user_type = models.CharField(default=1,max_length=255,null=True)
    status = models.IntegerField(default=0,null=True)

class Notification(models.Model):

    user  = models.ForeignKey(CustomUser, on_delete=models.CASCADE,null=True)
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

class Employer(models.Model):

    user =  models.ForeignKey(CustomUser, on_delete=models.CASCADE,null=True)
    company_name = models.CharField(max_length=255,null=True)
    company_type = models.CharField(max_length=255,choices=COMPANY_CATEGORIES,default="OTHER",null=True)
    domain = models.CharField(max_length=255,choices=BUSINESS_DOMAINS,default="OTHER",null=True)
    about = models.TextField(blank=True)
    mobile = models.CharField(max_length=20, null=True)
    founded_year  = models.PositiveSmallIntegerField(null=True, blank=True)
    employee_count = models.PositiveIntegerField(null=True, blank=True)
    website = models.CharField(max_length=255,null=True)
    linkedn = models.CharField(max_length=255,null=True)
    gstin = models.CharField(max_length=255,null=True)
    logo = models.ImageField(upload_to='images/',blank=True,null=True)
    street_address = models.TextField(max_length=255,null=True)
    district = models.CharField(max_length=255,null=True)
    state = models.CharField(max_length=255,null=True)
    pincode = models.CharField(max_length=255,null=True)
    headquarters = models.CharField(max_length=255,null=True)
    is_verified = models.IntegerField(default=0,null=True)
    verification_requested = models.IntegerField(default=0,null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)           
    approved_at = models.DateTimeField(null=True, blank=True)


class Job(models.Model):

    employer = models.ForeignKey(Employer,on_delete=models.CASCADE,null=True)
    designation = models.CharField(max_length=255,null=True)
    description = models.TextField(null=True, blank=True)
    employment_type = models.CharField(max_length=2, choices=EMPLOYMENT_TYPES, default="FT")
    experience_min = models.PositiveIntegerField(default=0)
    experience_max = models.PositiveIntegerField(default=0)
    work_mode  = models.CharField(max_length=50, choices=WORK_MODE_CHOICES, default="All jobs")
    openings = models.PositiveIntegerField(default=1)
    salary = models.CharField(max_length=100, null=True, blank=True)  
    eligibility = models.TextField(null=True, blank=True,help_text="education separated by new lines")  
    benefits = models.TextField(null=True, blank=True, help_text="List benefits separated by or new lines")
    requirements = models.TextField(null=True, blank=True,help_text="List benefits separated by or new lines")
    responsibilities = models.TextField(null=True, blank=True,help_text="List benefits separated by or new lines")
    posting_date = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.IntegerField(default=0,null=True)

class Candidate(models.Model):

    candidate = models.ForeignKey(CustomUser,on_delete=models.CASCADE,null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    mobile = models.CharField(max_length=15, null=True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)
    experience_type = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='Fresher',null=True)
    skills = models.TextField(help_text="Comma-separated list of key skills", null=True, blank=True)
    about_me = models.TextField(null=True, blank=True)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    is_verified = models.IntegerField(default=0,null=True)
    verification_requested = models.IntegerField(default=0,null=True)
    completion = models.IntegerField(default=0,null=True)

    def calc_completion(self) -> int:
        
        candidate_fields = [
            'gender', 'date_of_birth', 'mobile', 'location',
            'experience_type', 'skills', 'about_me',
            'resume', 'profile_pic',
        ]
        education_fields = [
            'degree_title', 'specialization', 'university', 'start_year',
            'passing_year', 'course_type', 'grading_scale', 'score',
        ]
        user_fields = [
            'username', 'email', 'first_name', 'last_name',
        ]
        
        total    = len(candidate_fields) + len(user_fields) + len(education_fields)
        filled   = 0

        for f in user_fields:
            if getattr(self.candidate, f):         
                filled += 1

        for f in candidate_fields:
            if getattr(self, f):
                filled += 1

        edu = Education.objects.filter(candidate=self).first()

        if edu:
            for f in education_fields:
                if getattr(edu,f):
                    filled +=1
        
        percent = int((filled / total) * 100)
        return percent

class Education(models.Model):

    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE,null=True)
    degree_title  = models.CharField(max_length=150,null=True) 
    specialization = models.CharField(max_length=150, blank=True,null=True)
    university = models.CharField(max_length=255, null=True, blank=True)
    start_year = models.SmallIntegerField(null=True, blank=True)
    passing_year = models.PositiveIntegerField(null=True, blank=True)
    course_type  = models.CharField(max_length=15, choices=COURSE_TYPE, blank=True,null=True)
    grading_scale = models.CharField(max_length=5,  choices=GRADING_SCALE, blank=True,null=True)
    score  = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Enter only the numeric value (e.g. 8.5 or 75.00)")


class Application(models.Model):

    job = models.ForeignKey(Job,on_delete=models.CASCADE,null=True)
    candidate = models.ForeignKey(Candidate,on_delete=models.CASCADE,null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    status = models.IntegerField(default=0,null=True)
    profile_status = models.IntegerField(default=0,null=True)
    interview_datetime = models.DateTimeField(null=True, blank=True)
    interview_mode = models.CharField(max_length=30, null=True, blank=True)  
    interview_link_or_venue = models.TextField(null=True, blank=True)
 

class JobAlert(models.Model):

    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE,null=True)
    employer = models.ForeignKey(Employer, on_delete=models.CASCADE,null=True)
    job_title = models.CharField(max_length=100, blank=True, null=True)