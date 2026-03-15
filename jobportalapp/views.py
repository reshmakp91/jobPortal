from django.shortcuts import render,redirect
from django.contrib.auth.models import User, auth
from django.contrib.auth import authenticate, login
from django.contrib import messages
from jobportalapp.models import Notification,CustomUser,Employer,Job,Application,Candidate,Education,JobAlert
from jobportalapp.models import COMPANY_CATEGORIES,BUSINESS_DOMAINS,EMPLOYMENT_TYPES,WORK_MODE_CHOICES,COURSE_TYPE,GRADING_SCALE
from django.core.mail import send_mail
from django.conf import settings
import random
from django.utils import timezone
import os
from django.contrib.auth.hashers import check_password
from datetime import timedelta
from django.db.models import Q



def home(request):
    return render(request,'home/home.html')

def register_emp(request):

    return render(request,'home/register_emp.html',{'COMPANY_CATEGORIES':COMPANY_CATEGORIES,'BUSINESS_DOMAINS':BUSINESS_DOMAINS})

def register_seek(request):
    
    return render(request,'home/register_seeker.html')

def log(request):
    return render(request,'home/login.html')

def logout(request):

    auth.logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('home')

def reg_emp(request):

    if request.method == 'POST':
        company_name = request.POST['company_name']
        about = request.POST['about']
        company_type = request.POST['company_type']
        domain = request.POST['domain']
        employee_count = request.POST['employee_count']
        username = request.POST['username']
        website = request.POST['website']
        linkedn = request.POST['linkedn']
        founded_year = request.POST['founded_year']
        email = request.POST['email']
        mobile = request.POST['mobile']
        addr = request.POST['addr']
        district = request.POST['district']
        state = request.POST['state']
        pincode = request.POST['pincode']
        head = request.POST['head']
        gstin = request.POST['gstin']
        logo = request.FILES['logo']
        user_type = request.POST['user_type']


        if Employer.objects.filter(company_name=company_name).exists():
            messages.info(request,"Company name already exists.")
            return redirect('register_emp')
        
        if CustomUser.objects.filter(email=email,user_type='2').exists():
            messages.info(request,"Company with same email already exists.")
            return redirect('register_emp')
        
        elif not email.endswith('.com'):
            messages.info(request,"Invalid Email!!")
            return redirect('register_emp')
        
        if Employer.objects.filter(website=website).exists():
            messages.info(request,"Company with same website already exists.")
            return redirect('register_emp')
        
        if Employer.objects.filter(linkedn=linkedn).exists():
            messages.info(request,"Company with same linkedn profile already exists.")
            return redirect('register_emp')
                
        if CustomUser.objects.filter(username=username).exists():
            messages.info(request,"Username already taken")
            return redirect('register_emp')
        
        if Employer.objects.filter(mobile=mobile).exists():
            messages.info(request,"Mobile Number already registered")
            return redirect('register_emp')
        
        user = CustomUser.objects.create_user(
            username=username,
            user_type=user_type,
            email=email
        )
        user.save()
        employer = Employer(
            user=user,
            company_name=company_name,
            company_type=company_type,
            domain=domain,
            about=about,
            mobile=mobile,
            founded_year=founded_year,
            employee_count=employee_count,
            website = website,
            linkedn = linkedn,
            gstin = gstin,
            logo = logo,
            street_address = addr,
            district = district,
            state = state,
            pincode = pincode,
            headquarters = head,
        )
        employer.save()
        messages.info(request,'Request for registration sent successfully! Please wait for admin approval.')
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"New employer pending approval: {company_name}",is_read=False)
        subject = 'Request for registration sent successfully - JobPortal Team'
        message = f"""
Dear {user.username},

Thank you for your interest in JobFind Portal. We will get back to you soon.

Best regards,  
The JobPort Team
"""
        send_mail(subject, message, settings.EMAIL_HOST_USER,[user.email])
        return redirect('register_emp')
    return render(request, "home/register_emp.html")

def reg_seek(request):

    if request.method == 'POST':

        fname = request.POST['fname']
        lname= request.POST['lname']
        email =request.POST['email']
        mobile = request.POST['mobile']
        gender = request.POST['gender']
        date_of_birth = request.POST['dob']
        experience_type = request.POST['experience_type']
        about_me = request.POST['about']
        username = request.POST['username']
        user_type = request.POST['user_type']
        skills = request.POST['skills']
        location = request.POST['location']

        if CustomUser.objects.filter(email=email,user_type='3').exists():
            messages.info(request,"Candidate with same email already exists.")
            return redirect('register_seek')
        elif not email.endswith('.com'):
            messages.info(request,"Invalid Email!!")
            return redirect('register_seek')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.info(request,"Username already taken")
            return redirect('register_seek')
        
        if Candidate.objects.filter(mobile=mobile).exists():
                messages.info(request,"Mobile already registered")
                return redirect('register_seek')
        
        user = CustomUser.objects.create_user(
            first_name = fname,
            last_name = lname,
            email = email,
            username = username,
            user_type = user_type
        )
        user.save()

        candidate = Candidate(
            candidate = user,
            gender = gender,
            mobile = mobile,
            experience_type = experience_type,
            skills = skills,
            about_me = about_me,
            date_of_birth = date_of_birth,
            location = location
        )
        candidate.save()
        messages.info(request,'Request for registration sent successfully! Please wait for admin approval.')
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"New candidate pending approval: {user.first_name}",is_read=False)
        subject = 'Request for registration sent successfully - JobPortal Team'
        message = f"""
Dear {user.username},

Thank you for your interest in JobFind Portal. We will get back to you soon.

Best regards,  
The JobPort Team
"""
        send_mail(subject, message, settings.EMAIL_HOST_USER,[user.email])
        return redirect('register_seek')

    return render(request, "home/register_seek.html")


def user_login(request):

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = auth.authenticate(request,username=username,password=password)
        if user is not None:
            if user.is_staff:
                login(request, user)
                messages.info(request,f'Hi, You are now logged in as {request.user.username}')
                return redirect('adminpanel')
            elif user.user_type == '2':
                login(request, user)
                messages.info(request,f'Hi, You are now logged in as {request.user.username}')
                return redirect('dashboard')
            elif user.user_type == '3':
                login(request, user)
                messages.info(request,f'Hi, You are now logged in as {request.user.username}')
                return redirect('seeker_home')
        else:
            messages.error(request, "Invalid username or password")
    return render(request,'home/login.html')



def adminpanel(request):

    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        
        return render(request, 'admin/adminpanel.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,
                                                        'notif_count': notif_count,'latest_notifs': latest_notifs,
                                                        'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs,
                                                        'total_employers':CustomUser.objects.filter(status=1,user_type='2').count(),
                                                        'total_candidates': CustomUser.objects.filter(status=1,user_type='3').count(),
                                                        'total_jobs': Job.objects.all().filter(status=1).count(),
                                                        'total_applicants': Application.objects.all().count(),
                                                        'total_approved': Application.objects.filter(status=2).count(),
                                                        'total_verified_companies': Employer.objects.filter(is_verified=True).count(),
                                                        'total_verified_candidates': Candidate.objects.filter(is_verified=True).count(),})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    
def admin_view_profile(request):

    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request,'admin/viewprofile.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,
                                                        'notif_count': notif_count,'latest_notifs': latest_notifs,
                                                        'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs,})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    
def admin_edit_profile(request):

    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request,'admin/editprofile.html', {'emp_req':emp_req,'seek_req':seek_req ,'unapproved_seek':unapproved_seek,'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    
def edit_username(request):

    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request,'admin/editusername.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    
def edit_uname(request):

    if request.method == 'POST':

        current_username = request.POST['current_username']
        new_username = request.POST['new_username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if current_username != request.user.username:
            messages.info(request, "Incorrect current username.")
            return redirect("edit_username")
        
        if CustomUser.objects.filter(username=new_username).exclude(pk=request.user.pk).exists():
            messages.error(request, "New username is already in use.")
            return redirect("edit_username")
        
        if current_username == new_username:
            messages.info(request,"Current username and new username are same...")
            return redirect("edit_username")
        
        if email != request.user.email:
            messages.info(request, "Incorrect Email Address.")
            return redirect("edit_username")
        user = authenticate(username=current_username, password=password)
        if user is None:
            messages.error(request, "Incorrect password.")
            return redirect("edit_username")
        else:
            if password != confirm_password:
                messages.info(request, "Passwords do not match")
                return redirect("edit_username")
            else:
                user.username = new_username
                user.save()
                auth.logout(request)
                messages.info(request,"Username changed successfully!! Login again")
                Notification.objects.create(user=user,message="Your username was changed successfully.")
                return redirect('login')

def edit_email(request):
    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request,'admin/editemail.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    

def editemail(request):
    
    if request.method == 'POST':

        current_email = request.POST['current_email']
        new_email = request.POST['new_email']
        username = request.POST['username']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if username != request.user.username:
            messages.info(request, "Incorrect username.")
            return redirect("edit_email")
        
        if current_email != request.user.email:
            messages.info(request, "Incorrect Email Address.")
            return redirect("edit_email")
        
        if not new_email.endswith('.com'):
            messages.info(request,"Invalid new Email!!")
            return redirect("edit_email")
        if CustomUser.objects.filter(email=new_email).exclude(pk=request.user.pk).exists():
            messages.info(request, "New Email is already in use.")
            return redirect("edit_email")
        if current_email == new_email:
            messages.info(request,"Current Email and new Email are same...")
            return redirect("edit_email")

        user = authenticate(username=username, password=password)

        if user is None:
            messages.info(request, "Incorrect password.")
            return redirect("edit_email")
        else:
            if password != confirm_password:
                messages.info(request, "Passwords do not match")
                return redirect("edit_email")
            else:
                user.email = new_email
                user.save()
                messages.info(request,"Email changed successfully!!")
                Notification.objects.create(user=user,message="Your email was changed successfully.")
                return redirect('admin_view_profile')  

def reset_password(request):

    if request.user.is_authenticated:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        employers = Employer.objects.all()
        if request.user.is_staff:
            unapproved_jobs = Job.objects.filter(status=0).count()
            unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
            unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
            emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
            seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
            
            return render(request,'admin/resetpassword.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs})
        elif request.user.user_type =='2':
             return render(request,'emp/reset_pass.html', {'notif_count': notif_count,'latest_notifs': latest_notifs})
        elif request.user.user_type =='3':
             return render(request,'seeker/reset_pass.html', {'employers':employers,'notif_count': notif_count,'latest_notifs': latest_notifs})
    else:
        messages.info(request,"Access denied. Please login view this page!!")
        return redirect('home')
    
def reset(request):

    if request.method == 'POST':
    
        current_password = request.POST['current_password']
        new_password = request.POST['new_password']
        confirm_password = request.POST['confirm_password']
        username = request.POST['username']
        email = request.POST['email']
        
        if username != request.user.username:
            messages.info(request, "Incorrect username.")
            return redirect("reset_password")
        
        if email != request.user.email:
            messages.info(request, "Incorrect Email Address.")
            return redirect("reset_password")
        
        user = authenticate(username=username, password=current_password)

        if user is None:
            messages.info(request, "Incorrect password.")
            return redirect("reset_password")
        else:
            if current_password == new_password:
                messages.info(request,"Current password and new password are same...")
                return redirect("reset_password")
            elif new_password != confirm_password:
                messages.info(request,"New Password and Confirm Password do not match..")
                return redirect("reset_password")
            else:
                user.password = new_password
                user.set_password(new_password)
                user.save()
                messages.info(request,"Password Changed...Login again")
                auth.logout(request)
                Notification.objects.create(user=user,message="Your password was changed successfully.")
                return redirect('login')
     
def all_notifications(request):

    if request.user.is_authenticated:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        notifs = Notification.objects.filter(user=request.user).order_by('-created_at')
    
        if notif_count < 20:
            notifs = Notification.objects.filter(user=request.user).order_by('is_read','-created_at')[:20]
        else:
            notifs=(Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at"))

        if request.user.is_staff:
            emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
            seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
            unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
            unapproved_jobs = Job.objects.filter(status=0).count()
            unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
            return render(request, 'admin/allnotifications.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,'notifs': notifs, 'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs})
        
        elif request.user.user_type == '2':
            return render(request, 'emp/allnotifications.html', {'notifs': notifs, 'notif_count': notif_count,'latest_notifs': latest_notifs})
       
        elif request.user.user_type == '3':
            employers = Employer.objects.all()
            return render(request, 'seeker/allnotifications.html', {'employers':employers,'notifs': notifs, 'notif_count': notif_count,'latest_notifs': latest_notifs})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    
def mark_notification_read(request, pk):

    if request.method == "POST":
        notif = Notification.objects.get(pk=pk, user=request.user)
        if not notif.is_read:
            notif.is_read = True
            notif.save()
    return redirect("all_notifications")

def approve_emp(request):

    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        notifs = Notification.objects.filter(user=request.user)
        employers = Employer.objects.all()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request, 'admin/approve_employers.html', {'unapproved_seek':unapproved_seek,'emp_req':emp_req,'seek_req':seek_req,'notifs': notifs, 'notif_count': notif_count,'latest_notifs': latest_notifs,'employers':employers,'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    
def approve_seek(request):

    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        notifs = Notification.objects.filter(user=request.user)
        seekers = Candidate.objects.all()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request, 'admin/approve_seekers.html', {'emp_req':emp_req,'seek_req':seek_req,'notifs': notifs, 'notif_count': notif_count,'latest_notifs': latest_notifs,'employers':employers,'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs,'unapproved_seek':unapproved_seek,'seekers':seekers})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')

def approve(request,pk):

    if request.user.is_authenticated and request.user.is_staff:

        user = CustomUser.objects.get(id=pk)
        user.status = 1
        password = str(random.randint(100000,999999))
        user.set_password(password)
        user.save()
        admin = CustomUser.objects.get(user_type='1')
        if user.user_type == '2':
            company = Employer.objects.get(user=user)
            company.approved_at = timezone.now()
            company.save()
            Notification.objects.create(user=admin,message=f"New employer {company.company_name} profile added!!")
        elif user.user_type == '3':
            candidate = Candidate.objects.get(candidate=user)
            candidate.approved_at = timezone.now()
            candidate.save()
            Notification.objects.create(user=admin,message=f"New candidate {candidate.candidate.first_name} profile added!!")
        subject = 'Your Account Has Been Approved - Welcome to JobPort'
        message = f"""
Dear {user.username},

Congratulations! Your account has been successfully approved by our admin team. You can now log in.

Here are your login details:
Username: {user.username}
Email: {user.email}
Password: {password}

Please keep this information secure.

What's Next?
- Log in to your profile
- Reset your password immediately
- Start creating job listings

If you face any issues or need support, feel free to contact us at {settings.EMAIL_HOST_USER}.

Thank you for choosing JobPort. We're excited to have you on board!

Best regards,  
The JobPort Team
"""
        send_mail(subject, message, settings.EMAIL_HOST_USER,[user.email])
        Notification.objects.create(user=user,message="Congratulations! Your account has been successfully approved by our admin team!!")
        if user.user_type == '2':
            return redirect('approve_emp')
        elif user.user_type == '3':
            return redirect('approve_seek')
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')

def employers(request):

    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        notifs = Notification.objects.filter(user=request.user)
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        approved_emp = CustomUser.objects.filter(status=1,user_type='2')
        employers = Employer.objects.filter(user__in=approved_emp)
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request, 'admin/employers.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,'notifs': notifs, 'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'employers':employers,'unapproved_jobs':unapproved_jobs})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    
def employer(request,pk):

    if request.user.is_authenticated and request.user.is_staff:
        employer = Employer.objects.get(id=pk)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        notifs = Notification.objects.filter(user=request.user)
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request, 'admin/employer_details.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,'notifs': notifs, 'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'employer':employer,'unapproved_jobs':unapproved_jobs})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')

def disapprove(request,pk):

    if request.user.is_authenticated and request.user.is_staff:
        user = CustomUser.objects.get(id=pk)
        email = user.email
        if user.user_type == '2':
            company = Employer.objects.get(user=user)
            Employer.objects.filter(user=user).delete()
            messages.info(request,'Employer request Disapproved')
            admin = CustomUser.objects.get(user_type='1')
            Notification.objects.create(user=admin,message=f"Employer {company.company_name} request rejected!!")
        
        elif user.user_type == '3':
            candidate = Candidate.objects.get(candidate=user)
            Candidate.objects.filter(candidate=user).delete()
            messages.info(request,'Candidate request Disapproved')
            admin = CustomUser.objects.get(user_type='1')
            Notification.objects.create(user=admin,message=f"Candidate {candidate.candidate.first_name} request rejected!!")
    
        subject = "Your Registration Request Has Been Rejected"
        message = (
            f"Dear {user.username},\n\n"
            "We regret to inform you that your  registration request has "
            "been disapproved by our admin team.\n\n"
            "Best regards,\nJobFind Team"
        )
        send_mail(subject,message,settings.EMAIL_HOST_USER,[email])
        user.delete()
        if user.user_type == '2':
            return redirect('approve_emp')
        elif user.user_type == '3':
            return redirect('approve_seek')
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')
    

def candidates(request):

    if request.user.is_authenticated and request.user.user_type=='1':

        candidates  = Candidate.objects.exclude(candidate__status=0)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        notifs = Notification.objects.filter(user=request.user)
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request,'admin/candidates.html',{'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,'notifs': notifs, 'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'candidates':candidates,'unapproved_jobs':unapproved_jobs})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def candidate_profile(request,pk):

    if request.user.is_authenticated and request.user.user_type=='1':
        candidate = Candidate.objects.get(id=pk)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        notifs = Notification.objects.filter(user=request.user)
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        educations = Education.objects.filter(candidate=candidate)
        applications = Application.objects.filter(candidate=candidate)
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request,'admin/candidate.html',{'applications':applications,'educations':educations,'unapproved_seek':unapproved_seek,'notifs': notifs, 
                                                      'notif_count': notif_count,'latest_notifs': latest_notifs,
                                                      'unapproved_emp':unapproved_emp,'candidate':candidate,'unapproved_jobs':unapproved_jobs,
                                                      'emp_req':emp_req,'seek_req':seek_req})
            
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def dashboard(request):
    
    if request.user.is_authenticated and request.user.user_type=='2':
        employer = Employer.objects.get(user=request.user)
        jobs = Job.objects.filter(employer=employer)
        total_posted_jobs = jobs.count()
        total_applicants = Application.objects.filter(job__in=jobs).count()
        total_scheduled = Application.objects.filter(job__in=jobs,status=2).count()
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        return render(request,'emp/dashboard.html',{'total_scheduled':total_scheduled,'total_applicants':total_applicants,'notif_count': notif_count,'latest_notifs': latest_notifs,'total_posted_jobs': total_posted_jobs,})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def emp_view_profile(request):

    if request.user.is_authenticated and request.user.user_type=='2':
        employer=Employer.objects.get(user=request.user)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        notifs = Notification.objects.filter(user=request.user).order_by('-created_at')
        return render(request,'emp/viewprofile.html',{'notifs':notifs,'notif_count': notif_count,'latest_notifs': latest_notifs,'employer':employer})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def emp_edit_profile(request):

    if request.user.is_authenticated and request.user.user_type=='2':
        employer=Employer.objects.get(user=request.user)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        return render(request,'emp/editprofile.html',{'notif_count': notif_count,'latest_notifs': latest_notifs,'employer':employer,'COMPANY_CATEGORIES':COMPANY_CATEGORIES,'BUSINESS_DOMAINS':BUSINESS_DOMAINS})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def edit_emp(request,pk):

    if request.method == 'POST':
        company_name = request.POST['company_name']
        about = request.POST['about']
        company_type = request.POST['company_type']
        domain = request.POST['domain']
        employee_count = request.POST['employee_count']
        username = request.POST['username']
        website = request.POST['website']
        linkedn = request.POST['linkedn']
        founded_year = request.POST['founded_year']
        email = request.POST['email']
        mobile = request.POST['mobile']
        addr = request.POST['addr']
        district = request.POST['district']
        state = request.POST['state']
        pincode = request.POST['pincode']
        head = request.POST['head']
        gstin = request.POST['gstin']
        user_type = request.POST['user_type']
        
        emp = Employer.objects.get(id=pk)
        user = emp.user 


        if Employer.objects.filter(company_name=company_name).exclude(id=emp.id).exists():
            messages.info(request,"Company name already exists.")
            return redirect('emp_edit_profile')
        
        if CustomUser.objects.filter(email=email,user_type='2').exclude(id=emp.user.id).exists():
            messages.info(request,"Company with same email already exists.")
            return redirect('emp_edit_profile')
        elif not email.endswith('.com'):
            messages.info(request,"Invalid Email!!")
            return redirect('emp_edit_profile')
        
        if Employer.objects.filter(website=website).exclude(id=emp.id).exists():
            messages.info(request,"Company with same website already exists.")
            return redirect('emp_edit_profile')
        
        if Employer.objects.filter(mobile=mobile).exclude(id=emp.id).exists():
            messages.info(request,"Company with same mobile number already exists.")
            return redirect('emp_edit_profile')
        
        if Employer.objects.filter(linkedn=linkedn).exclude(id=emp.id).exists():
            messages.info(request,"Company with same linkedn profile already exists.")
            return redirect('emp_edit_profile')
        
        if CustomUser.objects.filter(username=username).exclude(id=emp.user.id).exists():
            messages.info(request,"Username already taken")
            return redirect('emp_edit_profile')
        
        logo_file = request.FILES.get('logo')
        if logo_file:
            if emp.logo:
                emp.logo.delete(save=False)  
                emp.logo = logo_file
        
        emp.company_name = company_name
        emp.about = about 
        emp.company_type = company_type 
        emp.domain = domain 
        emp.employee_count = employee_count 
        user.username = username 
        emp.website = website 
        emp.linkedn = linkedn 
        emp.founded_year = founded_year 
        user.email = email 
        emp.mobile = mobile 
        emp.street_address = addr 
        emp.district = district 
        emp.state = state 
        emp.pincode = pincode 
        emp.headquarters = head 
        emp.gstin = gstin 
        emp.user.user_type = user_type

        emp.save()
        user.save()

        messages.info(request,"Details Updated successfully")
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"Employer {emp.company_name} updated their profile!!")
        Notification.objects.create(user=user,message=f"Your Profile updated successfully!!")
        return redirect('emp_view_profile')
    return redirect('emp_edit_profile')


def reset_user(request):

    if request.method == 'POST':
    
        current = request.POST['current']
        new_pass = request.POST['new']
        confirm_pass = request.POST['confirm']

        user = CustomUser.objects.get(id = request.user.id)
        if not check_password(current,user.password):
            messages.error(request,"Current Password is incorrect!!")
            return redirect('reset_password')
        if new_pass == confirm_pass:
            if len(new_pass)<6 or not any(char.isupper() for char in new_pass) or not any(char.isdigit() for char in new_pass) or not any(char in '!@#$%^&*()_+=[]{}|\;:,.<>?/~' for char in new_pass):
                messages.error(request,"Password must be atleast 6 characters long and contain atleast 1 uppercase, 1 digit and 1 special character")
                return redirect("reset_password")
            else:
                user.password = new_pass
                user.set_password(new_pass)
                user.save()
                messages.info(request,"Password Changed...")
                send_mail('Password changed',
                          f'Username : {user.username}\nNew Password : {new_pass}\nEmail : {user.email}',
                          settings.EMAIL_HOST_USER,[user.email]
                )
                Notification.objects.create(user=user,message=f"Your Password changed successfully!!")
                return redirect('login')
        else:
            messages.info(request,"New Password and Confirm Password do not match..")
            return redirect('reset_password')

def add_job(request):

    if request.user.is_authenticated and request.user.user_type=='2':
        employer=Employer.objects.get(user=request.user)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        return render(request,'emp/addjob.html',{'notif_count': notif_count,'latest_notifs': latest_notifs,'employer':employer,'WORK_MODE_CHOICES':WORK_MODE_CHOICES,'EMPLOYMENT_TYPES':EMPLOYMENT_TYPES})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def addpost(request):
    
    if request.method == 'POST':

        designation = request.POST['designation']
        description = request.POST['description']
        employment_type = request.POST['employment_type']
        work_mode = request.POST['work_mode']
        experience_min = request.POST['experience_min']
        experience_max = request.POST['experience_max']
        openings = request.POST['openings']
        salary = request.POST['salary']
        benefits = request.POST['benefits']
        req = request.POST['req']
        eligibility = request.POST['education']
        responsibilities = request.POST['role']
        
        job = Job(
            designation = designation,
            employer=Employer.objects.get(user=request.user),
            description = description,
            employment_type = employment_type,
            work_mode = work_mode,
            experience_min = experience_min,
            experience_max = experience_max,
            openings = openings,
            salary =salary,
            eligibility = eligibility,
            benefits = benefits,
            requirements = req,
            responsibilities = responsibilities
        )
        employer = Employer.objects.get(user=request.user)
        job.save()
        messages.info(request,'Request send to admin!! Please wait for admin approval.')
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"New Job Post pending approval: {employer.company_name}",is_read=False)
        return redirect('add_job')
    return render(request, "home/addjob.html")


def approve_job(request):

    if request.user.is_authenticated and request.user.is_staff:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        jobs = Job.objects.all()
        pending_jobs = Job.objects.filter(status=0)
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        return render(request, 'admin/approvejob.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,'notif_count': notif_count,'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,'jobs':jobs,'unapproved_jobs':unapproved_jobs,'pending_jobs':pending_jobs})
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')


def approve_jobpost(request,pk):

    if request.user.is_authenticated and request.user.is_staff:

        job = Job.objects.get(id=pk)
        job.status = 1
        job.posting_date = timezone.now()
        job.save()
        employer=job.employer
        Notification.objects.create(user=job.employer.user,message=f"Your  job {job.designation} is now Live!!")
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"New job Post :  {job.designation} by {job.employer.company_name} added to Portal!!")
        subject = "Job Post Approved - JobFind"
        message = f"""Dear {job.employer.user.username},

Your job posting titled **"{job.designation}"** has been approved and is now live on JobFind.

Thank you for using our platform to find the right talent.

If you have any questions or need further assistance, feel free to reach out.

Best regards,  
JobFind Team
"""
        send_mail(subject, message, settings.EMAIL_HOST_USER, [job.employer.user.email])
        cand_qs = (JobAlert.objects.filter(Q(job_title__iexact=job.designation) | Q(employer=employer)).values_list('candidate_id').distinct())
        candidates = Candidate.objects.filter(id__in=cand_qs)

        for cand in candidates:
            user = cand.candidate
            Notification.objects.create(user=user,message=f"New Job alert : {job.designation} at {employer.company_name}")
            subject = f"New Job Posted: {job.designation} at {employer.company_name}"
            message = f"""
Hi {user.first_name},

A new job matching your alert has been posted.

Job Title: {job.designation}
Company: {employer.company_name}
Experience: {job.experience_min} to {job.experience_max} years
Work Mode: {job.work_mode}
Employment Type: {job.employment_type}

Visit your dashboard to learn more and apply.

Best regards,  
JobPort Team
"""
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])
        return redirect('approve_job')
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')


def reject_jobpost(request,pk):

    if request.user.is_authenticated and request.user.is_staff:

        job = Job.objects.get(id=pk)
        job.status = 3
        job.save()
        Notification.objects.create(user=job.employer.user,message=f"Your request for posting job {job.designation} rejected by admin team!!")
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"job Post Rejected :  {job.designation} by {job.employer.company_name} rejected")
        subject = "Job Post Rejected - JobFind"
        message = f"""Dear {job.employer.user.username},

Your job posting titled **"{job.designation}"** has been rejected on JobFind. Please make necessary changes in details and send request again.

Thank you for using our platform to find the right talent.

If you have any questions or need further assistance, feel free to reach out.

Best regards,  
JobFind Team
"""

        send_mail(subject, message, settings.EMAIL_HOST_USER, [job.employer.user.email])
        return redirect('approve_job')
    else:
        messages.info(request,"Access denied. Please login as admin to view this page!!")
        return redirect('home')

def jobs(request):

    if request.user.is_authenticated:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        jobfilter = request.GET.get("q")  
        posted = request.GET.get("posted")
        if request.user.user_type=='2':
            employer=Employer.objects.get(user=request.user)
            base_qs   = Job.objects.filter(employer=employer)
        elif request.user.user_type=='1':
            base_qs   = Job.objects.all()
        
        if jobfilter in {"0", "1", "2","3"}:            
            jobs = base_qs.filter(status=int(jobfilter))
        else:                                          
            jobs = base_qs

        if posted in {"7", "14", "21", "30"}:
            days = int(posted)
            date_limit  = timezone.now() - timedelta(days=days)
            jobs = jobs.filter(posting_date__gte=date_limit)
        
        if request.user.user_type=='1':
            return render(request,'admin/jobs.html',{'unapproved_jobs':unapproved_jobs,'unapproved_seek':unapproved_seek,'unapproved_emp':unapproved_emp,'emp_req':emp_req,'seek_req':seek_req,'notif_count': notif_count,'latest_notifs': latest_notifs,'jobs':jobs,
                                                     'current_q': jobfilter,})
        elif request.user.user_type=='2':
            
            return render(request,'emp/jobs.html',{'current_posted':posted,'notif_count': notif_count,'latest_notifs': latest_notifs,'employer':employer,'jobs':jobs,'current_q': jobfilter})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def jobdetails(request,pk):

    if request.user.is_authenticated:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        job = Job.objects.get(id=pk)
        applicants = Application.objects.filter(job=job).count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        def split_by_newline(text):
            return [line.strip() for line in text.split('\n') if line.strip()] if text else []
        if request.user.user_type=='2':
            employer=Employer.objects.get(user=request.user)
            return render(request,'emp/job_details.html',{'notif_count': notif_count,'latest_notifs': latest_notifs,'employer':employer,'jobs':jobs,'job':job,'EMPLOYMENT_TYPES':EMPLOYMENT_TYPES,'WORK_MODE_CHOICES':WORK_MODE_CHOICES,
                                                            'eligibility_list': split_by_newline(job.eligibility),
                                                            'benefits_list': split_by_newline(job.benefits),
                                                            'requirements_list': split_by_newline(job.requirements),
                                                            'responsibilities_list': split_by_newline(job.responsibilities),
                                                            'applicants':applicants,
                                                            })
        elif request.user.user_type=='1':
            return render(request,'admin/job_details.html',{'notif_count': notif_count,'latest_notifs': latest_notifs,'job':job,
                                                            'eligibility_list': split_by_newline(job.eligibility),
                                                            'benefits_list': split_by_newline(job.benefits),
                                                            'requirements_list': split_by_newline(job.requirements),
                                                            'responsibilities_list': split_by_newline(job.responsibilities),
                                                            'applicants':applicants,
                                                            'emp_req':emp_req,'seek_req':seek_req,
                                                            'unapproved_jobs':unapproved_jobs,'unapproved_seek':unapproved_seek,
                                                            'unapproved_emp':unapproved_emp,})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')

def view_applicants(request,pk):

    if request.user.is_authenticated:
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        job = Job.objects.get(id=pk)
        applicants = Application.objects.filter(job=job)
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        context1= {'unapproved_jobs':unapproved_jobs,'unapproved_seek':unapproved_seek,'unapproved_emp':unapproved_emp,'job':job,'applicants':applicants,'notif_count': notif_count,'latest_notifs': latest_notifs,'emp_req':emp_req,'seek_req':seek_req}
        context = {'job':job,'applicants':applicants,'notif_count': notif_count,'latest_notifs': latest_notifs,}
        if request.user.user_type == '1':
            return render(request,'admin/view_applicants.html',context1)
        elif request.user.user_type == '2':
            return render(request,'emp/view_applicants.html',context)
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')

def editjobpage(request,pk):

    if request.user.is_authenticated and request.user.user_type=='2':
        employer=Employer.objects.get(user=request.user)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        job = Job.objects.get(id=pk)
        return render(request,'emp/editjobpage.html',{'notif_count': notif_count,'latest_notifs': latest_notifs,'employer':employer,'jobs':jobs,'job':job,'EMPLOYMENT_TYPES':EMPLOYMENT_TYPES,'WORK_MODE_CHOICES':WORK_MODE_CHOICES})

    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')

def edit_job(request,pk):
    
    job = Job.objects.get(id=pk)

    if request.method == 'POST':
        
        job.designation = request.POST['designation']
        job.description = request.POST['description']
        job.employment_type = request.POST['employment_type']
        job.work_mode = request.POST['work_mode']
        job.experience_min = request.POST['experience_min']
        job.experience_max = request.POST['experience_max']
        job.openings = request.POST['openings']
        job.salary = request.POST['salary']
        job.benefits = request.POST['benefits']
        job.requirements = request.POST['req']
        job.responsibilities = request.POST['role']
        job.eligibility = request.POST['eligibility']
        employer_id = request.POST['company']
        job.employer = Employer.objects.get(id=employer_id)
        job.save()
        messages.success(request, "Job details updated successfully.")
        Notification.objects.create(user=job.employer.user,message=f"Your job {job.designation} updated successfully!!")
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"Job details Updated :  {job.designation} by {job.employer.company_name}")
        subject = "Job Post Updated"
        message = f"""Dear {job.employer.user.username},

Your job posting titled "{job.designation}" has been updated successfully  on JobFind.

Thank you for using our platform to find the right talent.

If you have any questions or need further assistance, feel free to reach out.

Best regards,  
JobFind Team
"""
        send_mail(subject, message, settings.EMAIL_HOST_USER, [job.employer.user.email])
        return redirect('jobdetails', pk=job.id)  
    return render(request, 'emp/edit_job.html', {'job': job})


def close_job(request,pk):

    if request.user.is_authenticated and request.user.user_type=='2':

        job = Job.objects.get(id=pk)
        job.status = 2
        job.save()
        messages.success(request, f'Job opening closed. It will no longer be visible to users.')
        Notification.objects.create(user=job.employer.user,message=f"Your job {job.designation} closed successfully!!")
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"Job Closed :  {job.designation} by {job.employer.company_name}")
        return redirect('jobdetails', pk=job.id)  

def delete_job(request,pk):

    if request.user.is_authenticated and request.user.user_type=='2':

        job = Job.objects.get(id=pk)
        designation = job.designation
        employer = job.employer
        job.delete()
        messages.success(request, f"Job '{designation}' deleted successfully")
        Notification.objects.create(user=job.employer.user,message=f"Your job '{designation}' deleted successfully!!")
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"Job '{designation}' by '{employer.company_name}' deleted!!!")
        return redirect('jobs')  


def go_live(request,pk):

    if request.user.is_authenticated and request.user.user_type=='2':
    
        job = Job.objects.get(id=pk)
        job.status = 1
        job.save()
        messages.success(request, f'Job opening active again. It will  be visible to users.')
        Notification.objects.create(user=job.employer.user,message=f"Your job {job.designation} is now live again!!")
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"Job go Live again :  {job.designation} by {job.employer.company_name}")
        return redirect('jobdetails', pk=job.id)


def seeker_home(request):

    if request.user.is_authenticated and request.user.user_type=='3':
        employers = Employer.objects.all()
        jobs = Job.objects.filter(status=1)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]

        user = request.user
        candidate = Candidate.objects.get(candidate=user)

        completion = candidate.calc_completion()        
        candidate.completion = completion
        candidate.save()

        q = request.GET.get('q')
        location = request.GET.get('location')
        posted = request.GET.get('posted')
        job_type = request.GET.get('job_type')

        if q:
            jobs = jobs.filter(Q(designation__icontains=q))

        if location:
            jobs = jobs.filter(Q(employer__district__icontains=location) | Q(employer__state__icontains=location))

        if posted:
            try:
                days = int(posted)
                date_limit = timezone.now() - timedelta(days=days)
                jobs = jobs.filter(posting_date__gte=date_limit)
            except ValueError:
                pass

        if job_type:
            jobs = jobs.filter(employment_type =job_type)

        return render(request,'seeker/dashboard.html',{'employers':employers,'completion':completion,'jobs':jobs,'notif_count': notif_count,'latest_notifs': latest_notifs,
                                                       "current_q": q, "current_location": location, "current_posted": posted,"current_job_type": job_type,})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def view_job(request,pk):

    if request.user.is_authenticated and request.user.user_type=='3':
        employers = Employer.objects.all()
        job = Job.objects.get(id=pk)
        candidate = Candidate.objects.get(candidate=request.user)
        applicants = Application.objects.filter(job=job).count()

        if Application.objects.filter(candidate=candidate,job=job).exists():
            applied_status = 1
        else:
            applied_status = 0

        def split_by_newline(text):
            return [line.strip() for line in text.split('\n') if line.strip()] if text else []

        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        return render(request,'seeker/job_details.html',{
            'job':job,
            'candidate':candidate,
            'notif_count': notif_count,
            'latest_notifs': latest_notifs,
            'eligibility_list': split_by_newline(job.eligibility),
            'benefits_list': split_by_newline(job.benefits),
            'requirements_list': split_by_newline(job.requirements),
            'responsibilities_list': split_by_newline(job.responsibilities),
            'applicants':applicants,
            'applied_status':int(applied_status),
            'employers':employers
            })
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def profile(request):

    if request.user.is_authenticated and request.user.user_type=='3':
        employers = Employer.objects.all()
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        user = request.user
        candidate = Candidate.objects.get(candidate=user)
        educations = Education.objects.filter(candidate=candidate)
        applications = Application.objects.filter(candidate=candidate).select_related('job', 'job__employer')
        
        return render(request,'seeker/viewprofile.html',{
            'notif_count': notif_count,
            'latest_notifs': latest_notifs,
            'candidate': candidate,
            'educations': educations,
            'applications': applications,
            'employers':employers
            })
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def edit_personal(request,pk):

    candidate = Candidate.objects.get(id=pk)
    user = candidate.candidate

    if request.method == 'POST':

        user.first_name = request.POST['fname']
        user.last_name= request.POST['lname']
        email = request.POST['email']
        username = request.POST['username']
        mobile = request.POST['mobile']
        candidate.gender = request.POST['gender']
        candidate.date_of_birth = request.POST['dob']
        candidate.location = request.POST['location']
        candidate.skills = request.POST['skills']
        candidate.about_me = request.POST['about']
        candidate.experience_type = request.POST['experience_type']

        if 'resume' in request.FILES:                     
            if candidate.resume:                         
                candidate.resume.delete(save=False)       
            candidate.resume = request.FILES['resume']   

        if 'profile_pic' in request.FILES:               
            if candidate.profile_pic:
                candidate.profile_pic.delete(save=False)
            candidate.profile_pic = request.FILES['profile_pic']

        if CustomUser.objects.filter(email=email,user_type='3').exclude(id=user.id).exists():
            messages.info(request,"Candidate with same email already exists.")
            return redirect('profile')
        elif not email.endswith('.com'):
            messages.info(request,"Invalid Email!!")
            return redirect('profile')
        if CustomUser.objects.filter(username=username).exclude(id=user.id).exists():
            messages.info(request,"Username already taken")
            return redirect('profile')

        if Candidate.objects.filter(mobile=mobile).exclude(id=candidate.id).exists():
            messages.info(request,"Mobile number already exists.")
            return redirect('profile')
        
        user.email = email
        user.username = username
        candidate.mobile=mobile
        user.save()

        candidate.save()
        completion = candidate.calc_completion()
        candidate.completion = completion
        candidate.save(update_fields=["completion"])
        messages.info(request,'Personal Details Updated')
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"{candidate.candidate.first_name} updated their profile")
        subject = 'Personal Details Updated - JobPortal Team'
        message = f"""
Dear {candidate.candidate.username},

YOur Personal Details Updated.

Best regards,  
The JobPort Team
"""
        send_mail(subject, message, settings.EMAIL_HOST_USER,[candidate.candidate.email])
        if completion == 100:
            messages.info(request, "Your profile is now 100% complete!")
            Notification.objects.create(user=request.user,message=f"Your profile is now fully completed.")
        return redirect('profile')
    return render(request,'seeker/viewprofile.html')

def add_education(request):

    candidate = Candidate.objects.get(candidate=request.user)

    if request.method == "POST":
        
        degree_title   = request.POST.get("degree_title")   
        specialization = request.POST.get("specialization") 
        university     = request.POST.get("university")    
        start_year     = request.POST.get("start_year")     
        passing_year   = request.POST.get("passing_year")   
        course_type    = request.POST.get("course_type")    
        grading_scale  = request.POST.get("grading_scale")  
        score          = request.POST.get("score")

        education = Education(
            candidate = candidate,
            degree_title=degree_title,
            specialization = specialization,
            university = university,
            start_year = start_year,
            passing_year = passing_year,
            course_type = course_type,
            grading_scale = grading_scale,
            score = score
        )
        education.save()
        messages.info(request,'Education Details Added')
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"{candidate.candidate.first_name} updated their profile")
        completion = candidate.calc_completion()
        candidate.completion = completion
        candidate.save(update_fields=["completion"])
        if completion == 100:
            messages.info(request, "Your profile is now 100% complete!")
            Notification.objects.create(user=request.user,message=f"Your profile is now fully completed.")
        return redirect('profile')
    return render(request,'seeker/viewprofile.html')

        
def edit_education(request,pk):

    education  = Education.objects.get(id=pk)
    candidate = education.candidate

    if request.method == "POST":
        
        degree_title   = request.POST.get("degree_title")   
        specialization = request.POST.get("specialization") 
        university     = request.POST.get("university")    
        start_year     = request.POST.get("start_year")     
        passing_year   = request.POST.get("passing_year")   
        course_type    = request.POST.get("course_type")    
        grading_scale  = request.POST.get("grading_scale")  
        score          = request.POST.get("score")          


        education.degree_title   = degree_title
        education.specialization = specialization
        education.university     = university
        education.start_year     = start_year 
        education.passing_year   = passing_year 
        education.course_type    = course_type
        education.grading_scale  = grading_scale
        education.score          = score 

        education.save()
        completion = candidate.calc_completion()
        candidate.completion = completion
        candidate.save(update_fields=["completion"])

        messages.info(request,'Education Details Updated')
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"{candidate.candidate.first_name} updated their profile")
        subject = 'Education Details Updated - JobPortal Team'
        message = f"""
Dear {candidate.candidate.username},

Your Education Details Updated.

Best regards,  
The JobPort Team
"""
        send_mail(subject, message, settings.EMAIL_HOST_USER,[candidate.candidate.email])
        if completion == 100:
            messages.info(request, "Your profile is now 100% complete!")
            Notification.objects.create(user=request.user,message=f"Your profile is now fully completed.")
        return redirect('profile')
    return render(request,'seeker/viewprofile.html')

def view_application(request,pk):

    if request.user.is_authenticated and request.user.user_type=='3':
        employers = Employer.objects.all()
        candidate = Candidate.objects.get(candidate=request.user)
        job = Job.objects.get(id=pk)
        application = Application.objects.filter(job=job, candidate=candidate).first()
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        return render(request,'seeker/application.html',{'employers':employers,'notif_count': notif_count,'latest_notifs': latest_notifs,'application':application})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')


def apply_job(request,pk):

    if request.method == 'POST':

        job = Job.objects.get(id=pk)
        candidate = Candidate.objects.get(candidate=request.user)
        application = Application.objects.create(job=job, candidate=candidate, status=0)
        application.status = 1
        application.save()

        messages.info(request, "You have successfully applied to this job!")
        Notification.objects.create(user=request.user,message=f"Job Application Success!Please wait for a message from employer..")
        admin = CustomUser.objects.get(user_type='1')
        Notification.objects.create(user=admin,message=f"{candidate.candidate.first_name} applied for {job.designation} ")
        employer = application.job.employer
        Notification.objects.create(user=employer.user,message=f"{candidate.candidate.first_name} applied for {job.designation}")
        subject = 'Job Application Success - JobPortal Team'
        message = f"""
Dear {candidate.candidate.username},

Job Application Success!Please wait for a message from employer..

Best regards,  
The JobPort Team
"""
        send_mail(subject, message, settings.EMAIL_HOST_USER,[candidate.candidate.email])
        return redirect('view_job',pk=application.job.pk)
    return redirect('view_job',pk=application.job.pk)

def candidate(request,pk,id):

    if request.user.is_authenticated and request.user.user_type=='2':
        
        candidate = Candidate.objects.get(id=pk)
        job = Job.objects.get(id=id)
        application = Application.objects.get(candidate=candidate,job=job)
        if application.profile_status == 0:
            application.profile_status = 1
            application.save(update_fields=["profile_status"])
            Notification.objects.create(user=candidate.candidate, message=f"The employer viewed your profile for '{job.designation}'.")
            subject = "Your profile was viewed by an employer"
            body = (
                f"Hi {candidate.candidate.first_name},\n\n"
                f"The employer has viewed your profile while reviewing "
                f"applications for the position '{job.designation}'. "
                f"We'll notify you when any further action is taken.\n\n"
                f"Best regards,\nJobPort Team"
            )
            send_mail(subject,body,settings.EMAIL_HOST_USER,[candidate.candidate.email],)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        educations = Education.objects.filter(candidate=candidate)
        return render(request,'emp/candidate.html',{'job':job,'candidate':candidate,'notif_count': notif_count,'latest_notifs': latest_notifs,'educations':educations})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def applied_jobs(request):
    
    if request.user.is_authenticated and request.user.user_type=='3':
        employers = Employer.objects.all()
        candidate = Candidate.objects.get(candidate=request.user)
        applications = Application.objects.filter(candidate=candidate).exclude(status=0)
        status  = request.GET.get("status")         
        profile = request.GET.get("profile")  
        if profile == "visited":
            applications = applications.filter(profile_status=1).exclude(status=0)
        elif profile == "not_visited":
            applications = applications.filter(profile_status=0).exclude(status=0)
        if status:
            applications = applications.filter(status=status).exclude(status=0)

        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]

        return render(request, 'seeker/applied_jobs.html', {
            'applications': applications.order_by("-submitted_at"),
            'notif_count': notif_count,
            'latest_notifs': latest_notifs,
            "current_status": status,
            "current_profile": profile,
            'employers':employers
        })
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    

def view_application_employer(request, application_id):
    
    if request.user.is_authenticated and request.user.user_type == '2':

        application = Application.objects.get(id=application_id)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        if application.status == 1 and application.status != 4:
            application.status = 4
            application.save(update_fields=["status"])
            Notification.objects.create( user=application.candidate.candidate, message=f"Your application for '{application.job.designation}' was viewed by the employer.")
            subject = "Your application was viewed!"
            body = (
                f"Hello {application.candidate.candidate.first_name},\n\n"
                f"The employer has viewed your application for the position "
                f"'{application.job.designation}'. If you are shortlisted you will "
                f"hear back soon.\n\nBest regards,\nJobPort Team"
            )
            send_mail(subject,body,settings.EMAIL_HOST_USER,[application.candidate.candidate.email],)

        return render(request, 'emp/view_application.html', {'application': application,'notif_count': notif_count,'latest_notifs': latest_notifs,})
    
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')
    
def view_application_admin(request,pk):

    if request.user.is_authenticated and request.user.user_type == '1':
        application = Application.objects.get(id=pk)
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()

        return render(request, 'admin/view_application.html', {'application': application,'notif_count': notif_count,
                                                               'latest_notifs': latest_notifs,'unapproved_emp':unapproved_emp,
                                                               'unapproved_jobs':unapproved_jobs,'unapproved_seek':unapproved_seek,
                                                               'emp_req':emp_req,'seek_req':seek_req})
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')

def accept_application(request, pk):

    application = Application.objects.get(id=pk)
    job = application.job
    candidate = application.candidate
    employer = job.employer
    admin = CustomUser.objects.get(user_type='1')

    if request.method == 'POST':

        if application.status == 2:       
            messages.info(request, "Application already accepted.")
            return redirect('view_applicants', job.id)

        application.status  = 2
        application.interview_datetime = request.POST.get('interview_datetime') 
        application.interview_mode  = request.POST.get('interview_mode')
        application.interview_link_or_venue = request.POST.get('venue')
        application.approved_at= timezone.now()
        application.save(update_fields=["status", "interview_datetime","interview_mode", "interview_link_or_venue","approved_at"])

        Notification.objects.create(user=employer.user,message= f"You scheduled an interview with {candidate.candidate.get_full_name()} for {job.designation}")
        Notification.objects.create(user=candidate.candidate,message= f"Congratulations! You have an interview scheduled for {job.designation} at {job.employer.company_name}.")
        Notification.objects.create(user=admin,message= f"{employer.company_name} accepted an applicant for {job.designation}.")

        email_subject = f"Interview scheduled - {job.designation}"
        email_body = f"""
Hi {candidate.candidate.first_name},

Great news! Your application for {job.designation} has been accepted.

**Interview Details**
• Date & Time : {application.interview_datetime}  
• Mode        : {application.interview_mode or 'To-be-decided'}  
• Venue / Link: {application.interview_link_or_venue or 'Will be shared soon'}

If you have any questions, feel free to reply to this email.

Best of luck!

Best regards,\nJobPort Team
"""

        send_mail(email_subject,email_body,settings.DEFAULT_FROM_EMAIL,[candidate.candidate.email])

        messages.success(request, "Application accepted and interview scheduled.")
        return redirect("view_applicants", job.id)
    return redirect("view_applicants", job.id)



def reject_application(request,pk):

    application = Application.objects.get(id=pk)
    job = application.job
    candidate = application.candidate
    employer = job.employer
    admin = CustomUser.objects.get(user_type='1')

    if request.method == 'POST':
        application.status  = 3
        application.save(update_fields=["status"])

        Notification.objects.create(user=employer.user,message= f"You rejected appliction from {candidate.candidate.get_full_name()} for {job.designation}")
        Notification.objects.create(user=candidate.candidate,message= f"Sorry ! Your application for {job.designation} is rejected by {job.employer.company_name}.")
        Notification.objects.create(user=admin,message= f"{employer.company_name} rejected an applicant for {job.designation}.")

        email_subject = f"Application Rejected – {job.designation}"
        email_body = f"""
Hi {candidate.candidate.first_name},

We appreciate your interest in the {job.designation} position at {employer.company_name}.

After careful consideration, we regret to inform you that your application has not been selected for further steps.

We encourage you to apply to other suitable roles in the future.

Best regards,  
JobPort Team
"""
        send_mail(email_subject, email_body, settings.DEFAULT_FROM_EMAIL, [candidate.candidate.email])

        messages.success(request, "Application rejected successfully.")
        return redirect("view_applicants", job.id)

    return redirect("view_applicants", job.id)

def subscribe_alert(request):

    if request.user.is_authenticated and request.user.user_type == '3':

        if request.method == 'POST':
            title = request.POST.get('title') or None
            employer_id = request.POST.get('employer_id') or None
            if employer_id:
                employer = Employer.objects.get(id=employer_id)
            else:
                employer=None
            candidate = Candidate.objects.get(candidate=request.user)
            JobAlert.objects.create(candidate=candidate,job_title=title,employer=employer)
            messages.success(request, "You've subscribed to job alerts successfully!")
            Notification.objects.create(user=request.user,message="You've subscribed to job alerts successfully!")
            return redirect('seeker_home')
    else:
        messages.info(request,"Access denied. Please login to view this page!!")
        return redirect('home')

def verify_profile_request(request):

    if request.user.is_authenticated and request.user.user_type == '2':
        employer = Employer.objects.get(user=request.user)
        if not employer.verification_requested and not employer.is_verified:
            employer.verification_requested = 1
            employer.save()
            admin = CustomUser.objects.get(user_type='1')
            Notification.objects.create(user=admin,message=f"{employer.company_name} requested profile verification.")
            messages.success(request, "Verification request sent to admin.")
        else:
            messages.info(request, "You have already requested verification.")
        return redirect('emp_view_profile') 
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    
def verify_profile_candidate(request):
    
    if request.user.is_authenticated and request.user.user_type == '3':
        candidate = Candidate.objects.get(candidate=request.user)
        if not candidate.verification_requested and not candidate.is_verified:
            candidate.verification_requested = 1
            candidate.save()
            admin = CustomUser.objects.get(user_type='1')
            Notification.objects.create(user=admin,message=f"{candidate.candidate.username} requested profile verification.")
            messages.success(request, "Verification request sent to admin.")
        else:
            messages.info(request, "You have already requested verification.")
        return redirect('profile') 
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    

def verification_requests(request):

    if request.user.is_authenticated and request.user.is_staff:

        employers = Employer.objects.filter(verification_requested=1)
        candidates = Candidate.objects.filter(verification_requested=1)
        emp_requests = Employer.objects.filter(verification_requested=True, is_verified=False)
        seek_requests = Candidate.objects.filter(verification_requested=True, is_verified=False)
        emp_req = emp_requests.count()
        seek_req = seek_requests.count()
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        return render(request, 'admin/verification_requests.html', {'employers':employers,'candidates':candidates,'unapproved_seek':unapproved_seek,'notif_count': notif_count,'latest_notifs': latest_notifs,
                                                                    'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs,
                                                                    'emp_requests': emp_requests,'emp_req':emp_req,'seek_requests':seek_requests,'seek_req':seek_req})
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    

def approve_verification(request, pk):

    if request.user.is_authenticated and request.user.is_staff:

        employer = Employer.objects.get(id=pk)
        employer.is_verified = 1
        employer.save()

        Notification.objects.create(user=employer.user, message="Your profile has been verified by the admin.")
        messages.success(request, f"{employer.company_name} verified successfully.")
        return redirect('verification_requests')
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    

def disapprove_verification(request,pk):

    if request.user.is_authenticated and request.user.is_staff:
        employer = Employer.objects.get(id=pk)
        employer.is_verified = 2
        employer.save()

        Notification.objects.create(user=employer.user, message="Your profile verification request disapproved by the admin.")
        messages.success(request, f"{employer.company_name} verification request disapproved.")
        return redirect('verification_requests')
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    

def approve_candidate_verification(request, pk):
    
    if request.user.is_authenticated and request.user.is_staff:
        
        candidate = Candidate.objects.get(id=pk)
        candidate.is_verified = 1
        candidate.save()

        Notification.objects.create(user=candidate.candidate, message="Your profile has been verified by the admin.")
        messages.success(request, f"{candidate.candidate.username} verified successfully.")
        return redirect('verification_requests')
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    

def disapprove_candidate_verification(request,pk):

    if request.user.is_authenticated and request.user.is_staff:
        candidate = Candidate.objects.get(id=pk)
        candidate.is_verified = 2
        candidate.save()

        Notification.objects.create(user=candidate.candidate, message="Your profile verification request disapproved by the admin.")
        messages.success(request, f"{candidate.candidate.username} verification request disapproved.")
        return redirect('verification_requests')
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    
def delete_education(request,pk):

    if request.user.is_authenticated and request.user.user_type == '3':
        
        education = Education.objects.get(id=pk)
        education.delete()
        

        return redirect('profile')
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    

def delete_employer(request,pk):

    if request.user.is_authenticated and request.user.user_type == '1':

        employer = Employer.objects.get(id=pk)
        jobs = Job.objects.filter(employer=employer)
        for job in jobs:
            Application.objects.filter(job=job).delete()
        jobs.delete()
        user = employer.user
        employer.delete()
        user.delete()
        messages.success(request,f"Employer deleted.")
        return redirect("employers")
    else:
        messages.info(request, "Access denied.")
        return redirect('home')

def delete_candidate(request,pk):
    
    if request.user.is_authenticated and request.user.user_type == '1':
        candidate = Candidate.objects.get(id=pk)
        Application.objects.filter(candidate=candidate).delete()
        user = candidate.candidate
        candidate.delete()
        user.delete()
        messages.success(request,f"candidate deleted.")
        return redirect("candidates")
    else:
        messages.info(request, "Access denied.")
        return redirect('home')
    
def all_applications(request):

    if request.user.is_authenticated and request.user.user_type == '1':
        applications = Application.objects.all()
        notif_count = Notification.objects.filter(user=request.user, is_read=False).count()
        latest_notifs = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:3]
        unapproved_emp = CustomUser.objects.filter(status=0,user_type='2').count()
        unapproved_jobs = Job.objects.filter(status=0).count()
        unapproved_seek = CustomUser.objects.filter(status=0,user_type='3').count()
        emp_req = Employer.objects.filter(verification_requested=True, is_verified=False).count()
        seek_req = Candidate.objects.filter(verification_requested=True, is_verified=False).count()
        
        return render(request, 'admin/all_applications.html', {'emp_req':emp_req,'seek_req':seek_req,'unapproved_seek':unapproved_seek,
                                                        'notif_count': notif_count,'latest_notifs': latest_notifs,
                                                        'unapproved_emp':unapproved_emp,'unapproved_jobs':unapproved_jobs,
                                                        'applicants':applications,})
        