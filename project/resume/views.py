from django.shortcuts import render, redirect,get_object_or_404
from .forms import *
from .models import *
from django.contrib import messages
from django.urls import reverse
from datetime import datetime
from django.utils import timezone
from datetime import date
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from django.forms import modelformset_factory

def admin(request):
    if 'email' not in request.session:
        return redirect('loginuser')
    vacancy_count = Vacancy.objects.count()
    applicant_count = Candidate.objects.count()
    user_count = Login.objects.count()
    pending_count = Login.objects.filter(status=0).count()
    # print("DEBUG: VACANCY COUNT IS", vacancy_count)
    return render(request,'adminn.html', {'vacancy_count': vacancy_count,
     'applicant_count': applicant_count,'user_count': user_count,
        'pending_count': pending_count,})


def user(request):
    return render(request,'user.html')

def usernew(request):
    return render(request,'usernew.html')


def chat(request):
    return render(request,'chat.html')
def index(request):
    return render(request,'index.html')
def calculate_age(dob):
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

def candidate(request):
    if request.method == 'POST':
        form1 = UserForm(request.POST)
        form2 = LoginForm(request.POST)
        if form1.is_valid() and form2.is_valid():
            flag = form2.save(commit=False)
            flag.usertype = 'candidate'
            flag.save()
            flag1 = form1.save(commit=False)
            flag1.loginid = flag
            # Set age before saving
            if flag1.dob:
                flag1.age = str(calculate_age(flag1.dob))
            flag1.save()
            return redirect('loginuser')
    else:
        form1 = UserForm()
        form2 = LoginForm()
    return render(request, 'candidate.html', {'form': form1, 'form2': form2})
def login(request):
    if request.method =='POST':
        form1=UserForm(request.POST)
        form2=LoginForm(request.POST)
        if form1.is_valid() and form2.is_valid():
            flag=form2.save(commit=False)
            flag.usertype='candidate'
            flag.save()
            flag1=form1.save(commit=False)
            flag1.loginid=flag
            flag1.save()
            return redirect('/')
    else:
        form1=UserForm()
        form2=LoginForm()
    return render(request, 'login.html', {'form':form1, 'form2':form2})

def adminreg(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            flag = form.save(commit=False)
            flag.usertype = 'admin'
            flag.status = 1 
            flag.save()
            return redirect('/')
    else:
        form = LoginForm()
    return render(request, 'adminreg.html', {'form': form})

def companys(request):
    if request.method =='POST':
        form3=CompanyForm(request.POST)
        print(form3)
        form2=LoginForm(request.POST)
        print(form2)
        if form2.is_valid() and form3.is_valid():
            flags=form2.save(commit=False)
            flags.usertype='company'
            flags.save()
            print(flags)
            flag1=form3.save(commit=False)
            flag1.loginid=flags
            flag1.save()
            print(flag1)
            return redirect('loginuser')
    else:
        form3=CompanyForm()
        form2=LoginForm()
    return render(request, 'company.html', {'form3':form3, 'form2':form2})
def expert(request):
    if request.method =='POST':
        form4=ExpertForm(request.POST)
        form2=LoginForm(request.POST)
        if form2.is_valid() and form4.is_valid():
            flag=form2.save(commit=False)
            flag.usertype='expert'
            flag.save()
            flag1=form4.save(commit=False)
            flag1.loginid=flag
            flag1.save()
            return redirect('loginuser')
    else:
        form4=ExpertForm()
        form2=LoginForm()
    return render(request, 'expert.html', {'form4':form4, 'form2':form2})
def datatable1(request):
    var=Candidate.objects.all()
    return render(request,'datatable1.html',{'var':var})
def datatable2(request):
    comp=Company.objects.all()
    return render(request,'datatable2.html',{'comp':comp})
def datatable3(request):
    var=Experts.objects.all()
    return render(request,'datatable3.html',{'var':var})
# def loginuser(request):
#     if request.method=='POST':
#         form=LoginForm1(request.POST)
#         if form.is_valid():
#             email=form.cleaned_data['email']
#             password=form.cleaned_data['password']
#             try:
#                 user=Login.objects.get(email=email)
#                 if user.password==password:
#                     request.session['usertype']=user.usertype
#                     request.session['email']=user.email
#                     if user.usertype=='candidate':
#                         return redirect('candidatepage')
#                     else:
#                         return redirect('companypage') 
#                 else:
#                     messages.error(request,'Invalid email or password')
#             except Login.DoesNotExist:
#                 messages.error(request,'Invalid user')
#         else:
#                 messages.error(request,'Invalid email or password')
#     else:
#        form=LoginForm1()
#     return render(request,'loginuser.html',{'form':form})

def loginuser(request):
    if request.method == 'POST':
        form = LoginForm1(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            try:
                user = Login.objects.get(email=email)
                if user.password == password:
                    if user.usertype == 'candidate':
                        # Candidates are always approved
                        request.session['usertype'] = user.usertype
                        request.session['email'] = user.email
                        return redirect('candidatepage')
                    elif user.usertype == 'admin':
                        if user.status == 1:        
                            request.session['usertype'] = user.usertype
                            request.session['email'] = user.email
                            return redirect('adminn')
                    elif user.usertype == 'company':
                        if user.status == 1:  # Approved
                            request.session['usertype'] = user.usertype
                            request.session['email'] = user.email
                            return redirect('companypage')
                        elif user.status == 0:  # Pending
                            messages.error(request, 'Your registration approval is pending. Please wait for admin approval.')
                        elif user.status == 2:  # Rejected
                            messages.error(request, 'Your registration has been rejected by the admin.')
                    elif user.usertype == 'expert':
                        if user.status == 1:  # Approved
                            request.session['usertype'] = user.usertype
                            request.session['email'] = user.email
                            return redirect('expertpage')
                        elif user.status == 0:  # Pending
                            messages.error(request, 'Your registration approval is pending. Please wait for admin approval.')
                        elif user.status == 2:  # Rejected
                            messages.error(request, 'Your registration has been rejected by the admin.')
                    else:
                        messages.error(request, 'Invalid user type.')
                else:
                    messages.error(request, 'Invalid email or password.')
            except Login.DoesNotExist:
                messages.error(request, 'Invalid user.')
        else:
            messages.error(request, 'Invalid email or password.')
    else:
        form = LoginForm1()
    return render(request, 'loginuser.html', {'form': form})

def logout(request):
   request.session.flush()
   return redirect('index')
def candidatepage(request):
     return render(request, 'candidatepage.html')
def expertpage(request):
    return render(request, 'expertpage.html')
def approve_expert(request, expert_id):
    expert_login = get_object_or_404(Login, id=expert_id, usertype='expert')
    expert_login.status = 1  # Approved
    expert_login.save()
    messages.success(request, f"Expert '{expert_login.email}' has been approved.")
    return redirect('datatable3')  # Adjust this to your expert list page

def reject_expert(request, expert_id):
    expert_login = get_object_or_404(Login, id=expert_id, usertype='expert')
    expert_login.status = 2  # Rejected
    expert_login.save()
    messages.success(request, f"Expert '{expert_login.email}' has been rejected.")
    return redirect('datatable3')  # Adjust this to your expert list page
def companypage(request):
    
    if 'email' in request.session:
        email = request.session['email']
        company = get_object_or_404(Login, email=email)  
        candidates = Login.objects.filter(
            sent_messages__receiverid=company
        ).distinct()
        return render(request, 'companypage.html', {'candidates': candidates})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')
  

def approve_company(request, company_id):
    company = get_object_or_404(Login, id=company_id, usertype='company')
    company.status = 1  # Approved
    company.save()
    messages.success(request, f"Company '{company.email}' has been approved.")
    return redirect('datatable2')  
def reject_company(request, company_id):
    company = get_object_or_404(Login, id=company_id, usertype='company')
    company.status = 2 
    company.save()
    messages.success(request, f"Company '{company.email}' has been rejected.")
    return redirect('datatable2')  
def editcandidate(request):
    if 'email' not in request.session:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')

    email = request.session['email']
    user = get_object_or_404(Login, email=email)
    candidate = get_object_or_404(Candidate, loginid=user)

    if request.method == 'POST':
        candidate_form = UserForm(request.POST, instance=candidate)

        if candidate_form.is_valid():
            candidate_obj = candidate_form.save(commit=False)
            if candidate_obj.dob:
                candidate_obj.age = str(calculate_age(candidate_obj.dob))
            candidate_obj.save()
            messages.success(request, 'Details updated successfully!')
            return redirect('candidatepage')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        candidate_form = UserForm(instance=candidate)

    return render(request, 'editcandidate.html', {
        'candidate_form': candidate_form,
        'email': user.email,  # passed separately
    })

def editcompany(request):   
    if 'email' in request.session:
        email = request.session['email']
        user = get_object_or_404(Login, email=email)
        company = get_object_or_404(Company, loginid=user)

        if request.method == 'POST':
            company_form = CompanyEdit(request.POST, instance=company)
            login_form = EmailForm(request.POST, instance=user)
            if company_form.is_valid() and login_form.is_valid():
                company_form.save()
                updated_user = login_form.save()  
                request.session['email'] = updated_user.email 
                messages.success(request, 'Details updated successfully!')
                return redirect('companypage')
            else:
                messages.error(request, 'Please correct the errors below.')
        else:
            company_form = CompanyEdit(instance=company)
            login_form = EmailForm(instance=user)

        return render(request, 'editcompany.html', {'company_form': company_form, 'login_form': login_form})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')
def editexpert(request):
    if 'email' in request.session:
        email = request.session['email']
        user = get_object_or_404(Login, email=email)
        expert = get_object_or_404(Experts, loginid=user)

        if request.method == 'POST':
            expert_form = ExpertForm(request.POST, instance=expert)
            login_form = EmailForm(request.POST, instance=user)
            if expert_form.is_valid() and login_form.is_valid():
                expert_form.save()
                updated_user = login_form.save()  
                request.session['email'] = updated_user.email 
                messages.success(request, 'Details updated successfully!')
                return redirect('expertpage')
            else:
                messages.error(request, 'Please correct the errors below.')
        else:
            expert_form = ExpertForm(instance=expert)
            login_form = EmailForm(instance=user)

        return render(request, 'editexpert.html', {'expert_form': expert_form, 'login_form': login_form})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')
def vacancyadd(request):
    if 'email' in request.session: 
        email = request.session['email']
        user = get_object_or_404(Login, email=email)  
        company = get_object_or_404(Company, loginid=user)  
        if request.method == 'POST': 
            form = VacancyForm(request.POST)
            if form.is_valid(): 
                vacancy = form.save(commit=False)
                vacancy.loginid = user  
                vacancy.save()  
                messages.success(request, 'Vacancy added successfully!')
                return redirect('vacancylist') 
            else:
                messages.error(request, 'Please correct the errors below.')
        else: 
            form = VacancyForm()
        today = timezone.now().date()
        return render(request, 'vacancyadd.html', {'form': form, 'today': today})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')
def vacancylist(request):
    if 'email' in request.session: 
        email = request.session['email']
        user = get_object_or_404(Login, email=email)  
        company = get_object_or_404(Company, loginid=user) 
        vacancies = Vacancy.objects.filter(loginid=user)

        return render(request, 'vacancylist.html', {'vacancies': vacancies})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser') 

def vacancyedit(request, vacancy_id): 
    if 'email' in request.session:  
        email = request.session['email']
        user = get_object_or_404(Login, email=email) 
        company = get_object_or_404(Company, loginid=user)  
        vacancy = get_object_or_404(Vacancy, id=vacancy_id, loginid=user)  
        if request.method == 'POST':  
            form = VacancyForm(request.POST, instance=vacancy)
            if form.is_valid(): 
                form.save() 
                messages.success(request, 'Vacancy updated successfully!')
                return redirect('vacancylist') 
            else:
                messages.error(request, 'Please correct the errors below.')
        else: 
            form = VacancyForm(instance=vacancy)

        
        return render(request, 'vacancyedit.html', {'form': form})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuer')  

def vacancysearch(request):
    job_name = request.GET.get('job_name', '').strip()
    job_category = request.GET.get('job_category', '').strip()
    business_name = request.GET.get('business_name', '').strip()
    vacancies = Vacancy.objects.select_related('loginid').all().order_by('-id')
    if job_name:
        vacancies = vacancies.filter(job_name__icontains=job_name)
    if job_category:
        vacancies = vacancies.filter(job_category__icontains=job_category)
    if business_name:
        vacancies = vacancies.filter(loginid__company__business_name__icontains=business_name)
    applied_jobs = []
    if 'email' in request.session:
        email = request.session['email']
        user = get_object_or_404(Login, email=email)
        applied_jobs = Apply.objects.filter(loginid=user).values_list('vacancyid', flat=True)
        return render(request, 'vacancysearch.html', {'vacancies': vacancies, 'applied_jobs': applied_jobs,'today':date.today()})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')

def vacancydelete(request, vacancy_id):
    vacancy = get_object_or_404(Vacancy, id=vacancy_id)
    vacancy.delete()
    messages.success(request, 'Vacancy deleted successfully!')
    return redirect('vacancylist')
def apply(request,vacancy_id):
    if 'email' in request.session:
        email = request.session['email']
        print(email)
        user = get_object_or_404(Login, email=email)
        print(user)
        vacancy = get_object_or_404(Vacancy, id=vacancy_id)
        if request.method == 'POST':
            form = ApplyForm(request.POST, request.FILES)
            if form.is_valid():
                apply = form.save(commit=False)
                apply.loginid = user
                apply.vacancyid = vacancy
                apply.save()
                messages.success(request, 'Application submitted successfully!')
                return redirect('vacancysearch')
            else:
                messages.error(request, 'Please correct the errors below.')
        else:
            form = ApplyForm()
        return render(request, 'apply.html', {'form': form})
    else:   
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')
def applylist(request):
    if 'email' in request.session:  
        email = request.session['email']
        user = get_object_or_404(Login, email=email)  
        candidate = get_object_or_404(Candidate, loginid=user)

        applies = Apply.objects.select_related('vacancyid__loginid').filter(loginid=user)

        # Attach company name to each application without modifying template logic
        for app in applies:
            try:
                company = Company.objects.get(loginid=app.vacancyid.loginid)
                app.vacancyid.loginid.company_name = company.business_name
            except Company.DoesNotExist:
                app.vacancyid.loginid.company_name = "N/A"

        return render(request, 'applylist.html', {
            'applies': applies,
            'candidate': candidate
        })
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')


def applydelete(request,apply_id):
    apply = get_object_or_404(Apply,id=apply_id)
    apply.delete()
    messages.success(request, 'Application deleted successfully!')
    return redirect('applylist')
# def applicantsview(request, vacancy_id):
#     if 'email' in request.session:
#         email = request.session['email']
#         print(email)
#         user = get_object_or_404(Login, email=email)
#         company = get_object_or_404(Company, loginid=user)
#         print(company)
#         vacancy = get_object_or_404(Vacancy, id=vacancy_id, loginid=user)
#         applies = Apply.objects.filter(vacancyid=vacancy_id).select_related('loginid__candidate')
#         print(applies)
#         for application in applies:
#             application.interview = Interview.objects.filter(applyid=application).first()
#         return render(request, 'applicantsview.html', {'applies': applies, 'vacancy': vacancy})
#     else:
#         messages.error(request, 'You must be logged in to access this page.')
#         return redirect('loginuser')
def applicantsview(request, vacancy_id):
    if 'email' in request.session:
        email = request.session['email']
        user = get_object_or_404(Login, email=email)
        company = get_object_or_404(Company, loginid=user)
        vacancy = get_object_or_404(Vacancy, id=vacancy_id, loginid=user)
        applicants = Apply.objects.filter(vacancyid=vacancy_id).select_related('loginid__candidate')

        return render(request, 'applicantsview.html', {
            'applicants': applicants,
            'vacancy': vacancy,
            'vacancy_id': vacancy.id  # ✅ Pass this to fix NoReverseMatch
        })
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')
# def update_status(request, applicant_id):
#     if request.method == 'POST':
#         status =(request.POST.get('status', 0))
#         applicant = get_object_or_404(Apply, id=applicant_id)
#         applicant.status = status
#         applicant.save()
#         messages.success(request, 'Applicant status updated successfully!')
#     return redirect('applicantsview', vacancy_id=applicant.vacancyid.id)

def accept_status(request, applicant_id):
    applicant = get_object_or_404(Apply, id=applicant_id)
    applicant.status = 1  # Accepted
    applicant.save()
    messages.success(request, 'Applicant status updated to Accepted!')
    return redirect('applicantsview', vacancy_id=applicant.vacancyid.id)

def reject_status(request, applicant_id):
    applicant = get_object_or_404(Apply, id=applicant_id)
    applicant.status = 2  # Rejected
    applicant.save()
    messages.success(request, 'Applicant status updated to Rejected!')
    return redirect('applicantsview', vacancy_id=applicant.vacancyid.id)

def scheduleinterview(request, apply_id):
    apply = get_object_or_404(Apply, id=apply_id)
    
    if 'email' in request.session:
        email = request.session['email']
        user = get_object_or_404(Login, email=email)
        company = get_object_or_404(Company, loginid=user)

        interview = InterviewSchedule.objects.filter(loginid=user, applyid=apply_id).first()

        if interview:
            return render(request, 'scheduleinterview.html', {'form': None, 'apply': apply, 'interview': interview})

        if request.method == 'POST':
            form = InterviewForm(request.POST)
            if form.is_valid():
                interview = form.save(commit=False)
                interview.loginid = user
                interview.applyid = apply
                interview.save()
                messages.success(request, 'Interview scheduled successfully!')
                return redirect('resultlist', vacancy_id=apply.vacancyid.id)
            else:
                messages.error(request, 'Please correct the errors below.')
        else:
            form = InterviewForm()

        return render(request, 'scheduleinterview.html', {'form': form, 'apply': apply, 'interview': None})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')
def interviewdetails(request, interview_id):
    if 'email' not in request.session:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')

    email = request.session['email']
    user = get_object_or_404(Login, email=email)

    interview = get_object_or_404(InterviewSchedule, id=interview_id)
    application = interview.applyid  # This gives you access to the Apply object

    return render(request, 'interviewdetails.html', {
        'application': application,
        'interview': interview
    })

def interviewlist(request):
    if 'email' not in request.session:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')

    email = request.session['email']
    user = get_object_or_404(Login, email=email)
    company = get_object_or_404(Company, loginid=user)

    interviews = Interview.objects.filter(
        applyid__vacancyid__loginid=user
    ).select_related('applyid__vacancyid', 'applyid__loginid__candidate')

    return render(request, 'interviewlist.html', {
        'company': company,
        'interviews': interviews
    })

def interviewedit(request, interview_id):
    if 'email' not in request.session:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')

    email = request.session['email']
    user = get_object_or_404(Login, email=email)
    interview = get_object_or_404(InterviewSchedule, id=interview_id, loginid=user)

    if request.method == 'POST':
        form = InterviewForm(request.POST, instance=interview)
        if form.is_valid():
            form.save()
            messages.success(request, 'Interview schedule updated successfully!')
            return redirect('interviewlist')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = InterviewForm(instance=interview)

    return render(request, 'interviewedit.html', {
        'form': form,
        'interview': interview
    })


def interviewlist(request):
    if 'email' in request.session:
        interviews = InterviewSchedule.objects.select_related('applyid__loginid__candidate').all()
        return render(request, 'interviewlist.html', {'interviews': interviews})
    else:
        messages.error(request, "Please login first.")
        return redirect('loginuser')

def delete_interview_schedule(request, interview_id):
    interview = get_object_or_404(InterviewSchedule, id=interview_id)
    interview.delete()
    messages.success(request, "Interview deleted successfully.")
    return redirect('interviewlist')

def update_interview_result(request, interview_id, result):
    interview = get_object_or_404(InterviewSchedule, id=interview_id)
    if result in ['Selected', 'Rejected']:
        interview.interview_result_status = result
        interview.save()
        messages.success(request, f"Candidate marked as {result}.")
    return redirect('interviewlist')
def api(request):
    return render(request,'api.html')


def complaints(request):
    if 'email' in request.session:
        email = request.session['email']
        user = get_object_or_404(Login, email=email)
        complaints = Complaints.objects.filter(loginid=user)

        if request.method == 'POST':
            subject = request.POST.get('subject', '').strip()
            complaint_text = request.POST.get('complaint', '').strip()

            if subject and complaint_text:
                Complaints.objects.create(loginid=user, subject=subject, complaint=complaint_text)
                messages.success(request, 'Complaint submitted successfully!')
                return redirect('viewcomplaints')
            else:
                messages.error(request, 'Both subject and complaint are required.')

        return render(request, 'complaints.html', {'complaints': complaints})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')
def viewcomplaints(request):
    if 'email' in request.session:
        email = request.session['email']
        user = get_object_or_404(Login, email=email)
        complaints = Complaints.objects.filter(loginid=user)
        return render(request, 'viewcomplaints.html', {'complaints': complaints})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')

def editcomplaint(request, complaint_id):
    complaint = get_object_or_404(Complaints, id=complaint_id)

    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        complaint_text = request.POST.get('complaint', '').strip()

        if subject and complaint_text:
            complaint.subject = subject
            complaint.complaint = complaint_text
            complaint.save()
            messages.success(request, 'Complaint updated successfully!')
            return redirect('viewcomplaints')
        else:
            messages.error(request, 'Both subject and complaint are required.')

    return render(request, 'editcomplaint.html', {'complaint': complaint})

def deletecomplaint(request, complaint_id):
    complaint = get_object_or_404(Complaints, id=complaint_id)
    complaint.delete()
    messages.success(request, 'Complaint deleted successfully!')
    return redirect('viewcomplaints')

def complaintlist(request):
    complaints = Complaints.objects.select_related('loginid').all()

    complaints_data = []
    for c in complaints:
        user_type = "Unknown"
        user_name = "-"
        
        # Check if it's a Candidate
        if hasattr(c.loginid, 'candidate'):
            user_type = "Candidate"
            user_name = c.loginid.candidate.name
        elif hasattr(c.loginid, 'company'):
            user_type = "Company"
            user_name = c.loginid.company.business_name
        
        complaints_data.append({
            'id': c.id,
            'subject': c.subject,
            'complaint': c.complaint,
            'reply': c.reply,
            'email': c.loginid.email,
            'user_type': user_type,
            'user_name': user_name,
        })

    return render(request, 'complaintlist.html', {'complaints': complaints_data})


def complaintreply(request, complaint_id):
    complaint = get_object_or_404(Complaints, id=complaint_id)

    if request.method == 'POST':
        reply = request.POST.get('reply', '').strip()
        if reply:
            complaint.reply = reply
            complaint.save()
            messages.success(request, 'Reply submitted successfully.')
            return redirect('complaintlist')
        else:
            messages.error(request, 'Reply cannot be empty.')

    return render(request, 'complaintreply.html', {'complaint': complaint})
def viewreply(request, complaint_id):
    if 'email' in request.session:
        email = request.session['email']
        user = get_object_or_404(Login, email=email)

        
        complaint = get_object_or_404(Complaints, id=complaint_id, loginid=user)

        return render(request, 'viewreply.html', {'complaint': complaint})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser')

def company_complaints(request):
    if 'email' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])

    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        complaint_text = request.POST.get('complaint', '').strip()

        if subject and complaint_text:
            Complaints.objects.create(
                loginid=login,
                subject=subject,
                complaint=complaint_text
            )
            messages.success(request, "Complaint submitted successfully!")
            return redirect('company_complaints')
        else:
            messages.error(request, "Both subject and complaint are required.")

    return render(request, 'company_complaints.html')


def company_view_complaints(request):
    if 'email' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    complaints = Complaints.objects.filter(loginid=login).order_by('-currdate')

    return render(request, 'company_view_complaints.html', {'complaints': complaints})
def company_edit_complaints(request, complaint_id):
    complaint = get_object_or_404(Complaints, id=complaint_id)

    if request.session.get('email') != complaint.loginid.email:
        messages.error(request, "Unauthorized access.")
        return redirect('company_view_complaints')

    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        complaint_text = request.POST.get('complaint', '').strip()
        if subject and complaint_text:
            complaint.subject = subject
            complaint.complaint = complaint_text
            complaint.save()
            messages.success(request, 'Complaint updated successfully!')
            return redirect('company_view_complaints')
        else:
            messages.error(request, 'Both subject and complaint are required.')

    return render(request, 'company_edit_complaints.html', {'complaint': complaint})


def delete_company_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaints, id=complaint_id)
    
    if request.session.get('email') == complaint.loginid.email:
        complaint.delete()
        messages.success(request, 'Complaint deleted successfully.')
    else:
        messages.error(request, "Unauthorized access.")
    
    return redirect('company_view_complaints')

def applicants(request):
    if 'email' in request.session: 
        email = request.session['email']
        user = get_object_or_404(Login, email=email)  
        company = get_object_or_404(Company, loginid=user) 
        vacancies = Vacancy.objects.filter(loginid=user)

        return render(request, 'applicants.html', {'vacancies': vacancies})
    else:
        messages.error(request, 'You must be logged in to access this page.')
        return redirect('loginuser') 

def chat_with_company(request, company_id):
    email = request.session.get('email')
    if not email:
        return redirect('loginuser')  

    sender = Login.objects.get(email=email)
    receiver = Login.objects.get(id=company_id)

    if request.method == 'POST':
        message_text = request.POST['message']
        Sendmessage.objects.create(
            message=message_text,
            senderid=sender,
            receiverid=receiver,
            datetime=timezone.now()
        )
        return redirect('chat_with_company', company_id=company_id)

    # Mark unread messages sent *to* the sender as read
    Sendmessage.objects.filter(
        senderid=receiver,
        receiverid=sender,
        is_read=False
    ).update(is_read=True)

    messages = Sendmessage.objects.filter(
        Q(senderid=sender, receiverid=receiver) |
        Q(senderid=receiver, receiverid=sender)
    ).order_by('datetime')

    return render(request, 'chat_with_company.html', {
        'messages': messages,
        'receiver': receiver,
        'sender': sender,
    })


def chat_with_candidates(request, user_id):
    email = request.session.get('email')
    if not email:
        return redirect('loginuser')  

    sender = Login.objects.get(email=email)
    receiver = Login.objects.get(id=user_id)

    if request.method == 'POST':
        msg = request.POST['message']
        Sendmessage.objects.create(
            message=msg,
            senderid=sender,
            receiverid=receiver,
            datetime=timezone.now()
        )
        return redirect('chat_with_candidates', user_id=user_id)

    # Mark unread messages sent *to* the sender as read
    Sendmessage.objects.filter(
        senderid=receiver,
        receiverid=sender,
        is_read=False
    ).update(is_read=True)

    messages = Sendmessage.objects.filter(
        Q(senderid=sender, receiverid=receiver) |
        Q(senderid=receiver, receiverid=sender)
    ).order_by('datetime')

    return render(request, 'chat_with_candidates.html', {
        'messages': messages,
        'receiver': receiver,
        'sender': sender,
    })


def candidate_inbox(request):
    if 'email' not in request.session:
        return redirect('loginuser')

    candidate = Login.objects.get(email=request.session['email'])

   
    contacts = Login.objects.filter(
        received_messages__senderid=candidate
    ).distinct()

    return render(request, 'candidate_inbox.html', {'contacts': contacts})

def company_inbox(request):
    if 'email' not in request.session:
        return redirect('loginuser')
    company = Login.objects.get(email=request.session['email'])
    contacts = Login.objects.filter(
        sent_messages__receiverid=company
    ).distinct()

    return render(request, 'company_inbox.html', {'contacts': contacts, 'company': company})

def schedule_exam(request, job_id):
    job = get_object_or_404(Vacancy, id=job_id)
    exam_schedule = ExamSchedule.objects.filter(job=job).first()
    if request.method == "POST":
        form = ExamScheduleForm(request.POST, instance=exam_schedule)
        if form.is_valid():
            exam_schedule = form.save(commit=False)
            exam_schedule.job = job
            exam_schedule.save()
            return redirect('exam_list')  
    else:
        form = ExamScheduleForm(instance=exam_schedule)
    return render(request, 'scheduleexam.html', {'form': form, 'job': job})

def exam_list(request):
    if 'email' not in request.session:
        return redirect('loginuser')
    email = request.session['email']
    company = get_object_or_404(Login, email=email)
    exams = ExamSchedule.objects.select_related('job').filter(job__loginid=company) 
    return render(request, 'exam_list.html', {'exams': exams})



def exam_details(request, job_id):
    if 'email' not in request.session:
        return redirect('loginuser')

    email = request.session['email']
    login = get_object_or_404(Login, email=email)
    print(">>> SESSION EMAIL:", request.session.get("email"))
    print(">>> Matching Apply Exists:",
    Apply.objects.filter(vacancyid_id=job_id, loginid__email=request.session.get("email")).exists()
)
    # Check if user has applied to the given job
    apply = Apply.objects.filter(loginid=login, vacancyid_id=job_id).first()

    if not apply:
        return render(request, 'exam_details.html', {'message': 'No application found for this job.'})

    if apply.status == 0:
        return render(request, 'exam_details.html', {'message': '⏳ Your application is under review.'})
    elif apply.status == 2:
        return render(request, 'exam_details.html', {'message': '❌ You have been rejected for this job.'})

    # Get exams scheduled for that job
    exams_raw = ExamSchedule.objects.filter(job_id=job_id)
    exams = []

    for exam in exams_raw:
        exams.append({
            'job': exam.job,
            'exam_date': exam.exam_date,
            'exam_time': exam.exam_time,
            'apply_id': apply.id,
            'has_questions': apply.questions_submitted,
            'exam_attended': apply.exam_attended
        })

    return render(request, 'exam_details.html', {'exams': exams, 'message': None})
def experts_list(request):
    specialization_query = request.GET.get('field', '')

    experts = Experts.objects.all().order_by('name')
    if specialization_query:
        experts = experts.filter(field__istartswith=specialization_query)

    return render(request, 'experts_list.html', {
        'experts': experts,
        'specialization_query': specialization_query,
    })

# def book_appointment(request, expert_id):
#     email = request.session.get('email')
#     expert = get_object_or_404(Experts, id=expert_id)
#     login = get_object_or_404(Login, email=email)
#     # Check if an appointment already exists for this user and expert
#     already_booked = Appointment.objects.filter(loginid=login, expert=expert).exists()
#     if already_booked:
#         messages.error(request, 'Appointment already scheduled with this expert.')
#         return render(request, 'book_appointment.html', {'already_booked': True, 'expert': expert})

#     if request.method == 'POST':
#         form = AppointmentForm(request.POST)
#         if form.is_valid():
#             appointment = form.save(commit=False)
#             appointment.loginid = login
#             appointment.expert = expert
#             appointment.save()
#             messages.success(request, 'Appointment booked successfully!')
#             return redirect('appointment_list')
#     else:
#         form = AppointmentForm()
#     return render(request, 'book_appointment.html', {'form': form, 'already_booked': False, 'expert': expert})

# def appointment_list(request):

#     login =get_object_or_404(Login,email=request.session['email'])
#     appointments = Appointment.objects.filter(loginid=login).order_by('date', 'time')
#     return render(request, 'appointment_list.html', {'appointments': appointments})


# def edit_appointment(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
#     if request.method == 'POST':
#         form = AppointmentForm(request.POST, instance=appointment)
#         if form.is_valid():
#             form.save()
#             messages.success(request, 'Appointment updated successfully!')
#             return redirect('appointment_list')
#     else:
#         form = AppointmentForm(instance=appointment)
#     return render(request, 'edit_appointment.html', {'form': form})

# def appointment_delete(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
#     appointment.delete()
#     messages.success(request, 'Appointment deleted successfully!')
#     return redirect('appointment_list')

# def expert_appointments(request):
#     if 'email' not in request.session:
#         return redirect('loginuser')
#     expert_login = get_object_or_404(Login, email=request.session['email'])
#     expert = get_object_or_404(Experts, loginid=expert_login)
#     appointments = Appointment.objects.filter(expert=expert).order_by('-date', '-time')
#     return render(request, 'expert_appointments.html', {'appointments': appointments})

# def approve_appointment(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
#     appointment.status = 1  # Accepted
#     appointment.save()
#     messages.success(request, 'Appointment approved successfully!')
#     return redirect('expert_appointments')

# def reject_appointment(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
#     appointment.status = 2  # Rejected
#     appointment.save()
#     messages.success(request, 'Appointment rejected successfully!')
#     return redirect('expert_appointments')


def book_expert(request, expert_id):
    if 'email' not in request.session:
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    candidate = get_object_or_404(Candidate, loginid=login)
    expert = get_object_or_404(Experts, id=expert_id)

    now = timezone.localtime()
    current_date = now.date()
    current_time = now.time()

    # Show only future slots
    slots = ExpertAvailability.objects.filter(
        expert=expert,
        is_booked=False
    ).filter(
        Q(date__gt=current_date) |
        Q(date=current_date, start_time__gt=current_time)
    ).order_by('date', 'start_time')

    if request.method == 'POST':
        slot_id = request.POST.get('slot_id')
        slot = get_object_or_404(ExpertAvailability, id=slot_id, expert=expert, is_booked=False)

        # 🛑 Check if the candidate already booked a slot with the same expert on the same date
        existing_booking = Booking.objects.filter(
            candidate=candidate,
            expert=expert,
            date=slot.date
        ).exists()

        if existing_booking:
            messages.error(request, "You have already booked a slot with this expert on this date.")
            return redirect('book_expert', expert_id=expert.id)

        try:
            with transaction.atomic():
                slot.is_booked = True
                slot.save()
                Booking.objects.create(
                    candidate=candidate,
                    expert=expert,
                    date=slot.date,
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    url=""
                )
                messages.success(request, "Booking confirmed!")
                return redirect('my_bookings')
        except ExpertAvailability.DoesNotExist:
            messages.error(request, "This slot was just booked by someone else.")

    return render(request, 'book_expert.html', {'expert': expert, 'slots': slots})

def my_bookings(request):
    if 'email' not in request.session:
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    candidate = get_object_or_404(Candidate, loginid=login)

    now = timezone.now()

    # Fetch only bookings that have not ended yet
    all_bookings = Booking.objects.filter(candidate=candidate).order_by('date', 'start_time')
    active_bookings = []

    for booking in all_bookings:
        session_end = timezone.make_aware(datetime.combine(booking.date, booking.end_time))
        if session_end > now:
            # Attach datetime to use in template logic
            booking.session_start = timezone.make_aware(datetime.combine(booking.date, booking.start_time))
            active_bookings.append(booking)

    return render(request, 'my_bookings.html', {
        'bookings': active_bookings,
        'current_datetime': now
    })
def add_availability(request):
    if 'email' not in request.session:
        return redirect('loginuser')
    login = get_object_or_404(Login, email=request.session['email'])
    expert = get_object_or_404(Experts, loginid=login)

    if request.method == 'POST':
        form = ExpertAvailabilityForm(request.POST)
        if form.is_valid():
            date = form.cleaned_data['date']
            start_time = form.cleaned_data['start_time']
            end_time = form.cleaned_data['end_time']

            # Check for overlapping slots
            overlap = ExpertAvailability.objects.filter(
                expert=expert,
                date=date,
                # Overlap condition:
                start_time__lt=end_time,
                end_time__gt=start_time
            ).exists()
            if overlap:
                messages.error(request, 'This slot overlaps with an existing slot!')
            else:
                availability = form.save(commit=False)
                availability.expert = expert
                availability.is_booked = False
                availability.save()
                messages.success(request, 'Availability slot added successfully!')
                return redirect('view_slots') 
    else:
        form = ExpertAvailabilityForm()

    slots = ExpertAvailability.objects.filter(expert=expert).order_by('date', 'start_time')
    return render(request, 'add_availability.html', {
        'form': form,
        'slots': slots,
    })


def delete_slot(request, slot_id):
    if 'email' not in request.session:
        return redirect('loginuser')
    login = get_object_or_404(Login, email=request.session['email'])
    expert = get_object_or_404(Experts, loginid=login)
    slot = get_object_or_404(ExpertAvailability, id=slot_id, expert=expert)
   
    Booking.objects.filter(
        expert=expert,
        date=slot.date,
        start_time=slot.start_time,
        end_time=slot.end_time
    ).delete()
    slot.delete()
    messages.success(request, "Slot and related booking deleted successfully!")
    return redirect('view_slots')

def view_slots(request):
    if 'email' not in request.session:
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    expert = get_object_or_404(Experts, loginid=login)

    # Get all slots (keep everything in DB)
    all_slots = ExpertAvailability.objects.filter(expert=expert).order_by('date', 'start_time')
    now = timezone.now()

    # Only show slots where the meeting has not ended yet
    upcoming_slots = []
    for slot in all_slots:
        try:
            end_datetime = datetime.combine(slot.date, slot.end_time)
            end_datetime = timezone.make_aware(end_datetime)
            if end_datetime > now:
                upcoming_slots.append(slot)
        except:
            # Optional: silently skip bad data
            continue

    return render(request, 'view_slots.html', {
        'slots': upcoming_slots,
        'now': now,
    })

def cancel_booking(request, booking_id):
    if 'email' not in request.session:
        return redirect('loginuser')
    login = get_object_or_404(Login, email=request.session['email'])
    candidate = get_object_or_404(Candidate, loginid=login)
    booking = get_object_or_404(Booking, id=booking_id, candidate=candidate)
  
    if hasattr(booking, 'start_time') and hasattr(booking, 'expert'):
        ExpertAvailability.objects.filter(
            expert=booking.expert,
            date=booking.date,
            start_time=booking.start_time,
            end_time=booking.end_time
        ).update(is_booked=False)
    booking.delete()
    messages.success(request, "Booking cancelled successfully!")
    return redirect('my_bookings')
def expert_bookings(request): 
    if 'email' not in request.session:
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    expert = get_object_or_404(Experts, loginid=login)

    now = timezone.now()

    # Get all bookings for this expert
    all_bookings = Booking.objects.filter(expert=expert).order_by('date', 'start_time')

    # Filter out completed meetings (i.e., past date and end time)
    upcoming_bookings = []
    for booking in all_bookings:
        booking_end_datetime = datetime.combine(booking.date, booking.end_time)
        booking_end_datetime = timezone.make_aware(booking_end_datetime)

        if booking_end_datetime >= now:
            upcoming_bookings.append(booking)

    return render(request, 'expert_bookings.html', {
        'bookings': upcoming_bookings,
        'now': now,
    })
def available_experts(request):
    if 'email' not in request.session:
        return redirect('loginuser')

    now = timezone.localtime()
    current_date = now.date()
    current_time = now.time()

    # Filter only those experts who have at least one future slot based on both date and start_time
    experts = Experts.objects.filter(
        expertavailability__is_booked=False
    ).filter(
        Q(expertavailability__date__gt=current_date) |
        Q(expertavailability__date=current_date, expertavailability__start_time__gt=current_time)
    ).distinct().order_by('name')

    return render(request, 'available_experts.html', {'experts': experts})

@csrf_exempt  
def save_appointment_url(request,id):
    if request.method == 'POST':
        data = json.loads(request.body)
        url = data.get('url')

        if url:
            appointment = get_object_or_404(Booking,id=id)
            
            appointment.url = url
          
            appointment.save()

            return JsonResponse({'success': True, 'message': 'URL saved successfully'})

        return JsonResponse({'success': False, 'message': 'No URL provided'}, status=400)

    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

def videocall(request,id):
    
    login = get_object_or_404(Login, email=request.session['email'])
    experts = get_object_or_404(Experts, loginid=login)
    booking = get_object_or_404(Booking, id=id)
    return render(request, 'videocall.html', {'var': booking})



def finished_meetings(request):
    if 'email' not in request.session:
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    expert = get_object_or_404(Experts, loginid=login)

    now = timezone.localtime()

    # Get finished bookings (past video calls)
    finished_bookings = Booking.objects.filter(
        expert=expert
    ).filter(
        Q(date__lt=now.date()) |
        Q(date=now.date(), end_time__lt=now.time())
    )

    # Get unbooked expired slots
    expired_slots = ExpertAvailability.objects.filter(
        expert=expert,
        is_booked=False
    ).filter(
        Q(date__lt=now.date()) |
        Q(date=now.date(), end_time__lt=now.time())
    )

    # Merge both into a single list
    combined_entries = []

    for booking in finished_bookings:
        combined_entries.append({
            'type': 'booking',
            'date': booking.date,
            'start_time': booking.start_time,
            'end_time': booking.end_time,
            'name': booking.candidate.name,
            'email': booking.candidate.loginid.email,
        })

    for slot in expired_slots:
        combined_entries.append({
            'type': 'slot',
            'date': slot.date,
            'start_time': slot.start_time,
            'end_time': slot.end_time,
            'name': 'Unbooked',
            'email': 'Unbooked',
        })

    # Sort by date and start_time (latest first)
    combined_entries.sort(key=lambda x: (x['date'], x['start_time']), reverse=True)

    return render(request, 'finished_meetings.html', {
        'combined_entries': combined_entries,
    })


def add_tips(request):
    if 'email' not in request.session:
        return redirect('loginuser')
    login = get_object_or_404(Login, email=request.session['email'])
    if request.method == 'POST':
        form = TipsForm(request.POST)
        if form.is_valid():
            tip = form.save(commit=False)
            tip.loginid = login
            tip.save()
            messages.success(request, 'Tips added successfully!')
            return redirect('tips_list')
    else:
        form = TipsForm()
    # Show only tips added by this expert
    tips = Tips.objects.filter(loginid=login)
    return render(request, 'add_tips.html', {'form': form, 'tips': tips})


def tips_list(request):
    if 'email' not in request.session:
        return redirect('loginuser')
    login = get_object_or_404(Login, email=request.session['email'])
    tips = Tips.objects.filter(loginid=login)
    return render(request, 'tips_list.html', {'tips': tips})

def edit_tips(request, tip_id):
    if 'email' not in request.session:
        return redirect('loginuser')
    login = get_object_or_404(Login, email=request.session['email'])
    tip = get_object_or_404(Tips, id=tip_id, loginid=login)
    if request.method == 'POST':
        form = TipsForm(request.POST, instance=tip)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tip updated successfully!')
            return redirect('tips_list')
    else:
        form = TipsForm(instance=tip)
    return render(request, 'edit_tips.html', {'form': form, 'tip': tip})


def delete_tips(request, tip_id):
    if 'email' not in request.session:
        return redirect('loginuser')
    login = get_object_or_404(Login, email=request.session['email'])
    tip = get_object_or_404(Tips, id=tip_id, loginid=login)
    tip.delete()
    messages.success(request, 'Tip deleted successfully!')
    return redirect('tips_list')
def view_tips(request):
    tips = Tips.objects.select_related('loginid').all().order_by('-created_at')
    return render(request, 'view_tips.html', {'tips': tips})

def forgot_password(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            phone_number = form.cleaned_data['phone_number']
            try:
                login = Login.objects.get(email=email)
                # Use loginid instead of login
                candidate = Candidate.objects.filter(loginid=login, contactno=phone_number).first()
                company = Company.objects.filter(loginid=login, contactno=phone_number).first()
                expert = Experts.objects.filter(loginid=login, contactno=phone_number).first()
                if candidate or company or expert:
                    request.session['reset_login_id'] = login.id
                    return redirect('reset_password')
                else:
                    messages.error(request, "Phone number does not match our records.")
            except Login.DoesNotExist:
                messages.error(request, "Email not found.")
    else:
        form = ForgotPasswordForm()
    return render(request, 'forgot_password.html', {'form': form})
def reset_password(request):
    login_id = request.session.get('reset_login_id')
    if not login_id:
        messages.error(request, "Session expired. Please try again.")
        return redirect('forgot_password')
    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            confirm_password = form.cleaned_data['confirm_password']
            if new_password != confirm_password:
                messages.error(request, "Passwords do not match.")
            else:
                login = Login.objects.get(id=login_id)
                login.password = new_password  # In production, hash the password!
                login.save()
                messages.success(request, "Password reset successful.")
                del request.session['reset_login_id']
                return redirect('loginuser')
    else:
        form = ResetPasswordForm()
    return render(request, 'reset_password.html', {'form': form})
def register(request):
    if request.method == 'POST':
        user_type = request.POST.get('user_type')
        if user_type == 'candidate':
            return redirect('candidate')
        elif user_type == 'company':
            return redirect('company')
        elif user_type == 'expert':
            return redirect('expert')
    return render(request, 'register.html')
def adminvacancy(request):
    if 'email' in request.session:
        vacancies = Vacancy.objects.select_related('loginid').order_by('-created_at')

        data = []
        for v in vacancies:
            company = Company.objects.filter(loginid=v.loginid).first()
            company_name = company.business_name if company else 'N/A'
            data.append({
                'id': v.id,
                'job_name': v.job_name,
                'job_category': v.job_category,
                'job_description': v.job_description,
                'no_of_vacancy': v.no_of_vacancy,
                'created_at': v.created_at,
                'lastdate': v.lastdate,
                'company_name': company_name
            })

        return render(request, 'adminvacancy.html', {'vacancies': data})
    else:
        return redirect('loginuser')

def about_page(request):
    return render(request, 'about.html')
def contactus(request):
    return render(request, 'contactus.html')
def faq_page(request):
    return render(request, 'faq.html')











# def create_resume(request):
#     cand = request.session.get("email")
#     userid = get_object_or_404(Candidate, loginid__email=cand)  # ✅ Corrected line

#     if request.method == 'POST':
#         resume_form = ResumeForm(request.POST)
#         work_experience_form = WorkExperienceForm(request.POST)
#         education_form = EducationForm(request.POST)
#         project_form = ProjectForm(request.POST)
#         certification_form = CertificationForm(request.POST)
#         language_form = LanguageForm(request.POST)

#         if resume_form.is_valid() and work_experience_form.is_valid() and education_form.is_valid() \
#                 and project_form.is_valid() and certification_form.is_valid() and language_form.is_valid():
#             resume = resume_form.save(commit=False)
#             resume.user = userid
#             resume.save()

#             work_experience = work_experience_form.save(commit=False)
#             work_experience.resume = resume
#             work_experience.save()

#             education = education_form.save(commit=False)
#             education.resume = resume
#             education.save()

#             project = project_form.save(commit=False)
#             project.resume = resume
#             project.save()

#             certification = certification_form.save(commit=False)
#             certification.resume = resume
#             certification.save()

#             language = language_form.save(commit=False)
#             language.resume = resume
#             language.save()

#             return redirect('resume_detail')

#     else:
#         resume_form = ResumeForm()
#         work_experience_form = WorkExperienceForm()
#         education_form = EducationForm()
#         project_form = ProjectForm()
#         certification_form = CertificationForm()
#         language_form = LanguageForm()

#     return render(request, 'resume_form.html', {
#         'resume_form': resume_form,
#         'work_experience_form': work_experience_form,
#         'education_form': education_form,
#         'project_form': project_form,
#         'certification_form': certification_form,
#         'language_form': language_form,
#     })



from django.forms import modelformset_factory

WorkExperienceFormSet = modelformset_factory(
    WorkExperience,
    form=WorkExperienceForm,  # 👈 Use your custom form
    extra=1,
    can_delete=False
)
EducationFormSet = modelformset_factory(
    Education,
    form=EducationForm,  # 👈 Use your custom form
    extra=1,
    can_delete=False
)
ProjectFormSet = modelformset_factory(
    Project,
    form=ProjectForm,  # 👈 Use your custom form
    extra=1,
    can_delete=False
)
CertificationFormSet = modelformset_factory(
    Certification,
    form=CertificationForm,  # 👈 Use your custom form
    extra=1,
    can_delete=False
)
LanguageFormSet = modelformset_factory(
    Language,
    form=LanguageForm,  # 👈 Use your custom form
    extra=1,
    can_delete=False
)
def create_resume(request):
    cand = request.session.get("email")
    userid = get_object_or_404(Candidate, loginid__email=cand)

    # WorkExperienceFormSet = modelformset_factory(WorkExperience, fields=('company', 'job_title', 'start_date', 'end_date', 'description'), extra=1, can_delete=True)
    # EducationFormSet = modelformset_factory(Education, fields=('institution', 'degree', 'field_of_study', 'start_year', 'end_year'), extra=1, can_delete=True)
    # ProjectFormSet = modelformset_factory(Project, fields=('title', 'description', 'technologies_used', 'project_link'), extra=1, can_delete=True)
    # CertificationFormSet = modelformset_factory(Certification, fields=('name', 'issuing_organization', 'issue_date', 'expiration_date', 'credential_url'), extra=1, can_delete=True)
    # LanguageFormSet = modelformset_factory(Language, fields=('name', 'proficiency'), extra=1, can_delete=True)

    if request.method == 'POST':
        resume_form = ResumeForm(request.POST)
        work_formset = WorkExperienceFormSet(request.POST, queryset=WorkExperience.objects.none())
        edu_formset = EducationFormSet(request.POST, queryset=Education.objects.none())
        proj_formset = ProjectFormSet(request.POST, queryset=Project.objects.none())
        cert_formset = CertificationFormSet(request.POST, queryset=Certification.objects.none())
        lang_formset = LanguageFormSet(request.POST, queryset=Language.objects.none())

        if resume_form.is_valid() and all([
            work_formset.is_valid(),
            edu_formset.is_valid(),
            proj_formset.is_valid(),
            cert_formset.is_valid(),
            lang_formset.is_valid()
        ]):
            resume = resume_form.save(commit=False)
            resume.user = userid
            resume.save()

            # Save each formset
            for formset in [work_formset, edu_formset, proj_formset, cert_formset, lang_formset]:
                instances = formset.save(commit=False)
                for instance in instances:
                    instance.resume = resume
                    instance.save()

            return redirect('cv_list')

    else:
        resume_form = ResumeForm()
        work_formset = WorkExperienceFormSet(queryset=WorkExperience.objects.none())
        edu_formset = EducationFormSet(queryset=Education.objects.none())
        proj_formset = ProjectFormSet(queryset=Project.objects.none())
        cert_formset = CertificationFormSet(queryset=Certification.objects.none())
        lang_formset = LanguageFormSet(queryset=Language.objects.none())

    return render(request, 'resume_form.html', {
        'resume_form': resume_form,
        'work_formset': work_formset,
        'edu_formset': edu_formset,
        'proj_formset': proj_formset,
        'cert_formset': cert_formset,
        'lang_formset': lang_formset,
    })
def cv_list(request):
    cand=request.session.get("email")
    userid=get_object_or_404(Candidate, loginid__email=cand)
    cvs = CV.objects.filter(user=userid)
    return render(request, 'cv_list.html', {'cvs': cvs})






def resume_detail(request,id):    
    # cand=request.session.get("user_id")
    # userid=get_object_or_404(Candidate, loginid=cand)
    resume = get_object_or_404(CV, id=id)
    
    context = {
        "resume": resume,
        "work_experiences": resume.work_experiences.all(),
        "educations": resume.resume_educations.all(),
        "certifications": resume.resume_certifications.all(),
        "languages": resume.resume_languages.all(),
        "projects": resume.resume_projects.all(),
    }
    
    return render(request,"cv.html", context)


# #pip install xhtml2pdf
# import pdfkit
# from django.http import HttpResponse
# from django.template.loader import get_template
# from django.shortcuts import get_object_or_404
# import tempfile
# import os

# def download_resume(request, resume_id):
#     # Fetch the resume object
#     resume = get_object_or_404(CV, id=resume_id)

#     # Context to pass to the template
#     context = {
#         "resume": resume,
#         "work_experiences": resume.work_experiences.all(),
#         "educations": resume.resume_educations.all(),
#         "certifications": resume.resume_certifications.all(),
#         "languages": resume.resume_languages.all(),
#         "projects": resume.resume_projects.all(),
#     }

#     # Load the HTML template
#     template_path = 'resume_pdf_template.html'  # Your resume template
#     template = get_template(template_path)
#     html = template.render(context)

#     # Specify the path to wkhtmltopdf if it's not in PATH
#     config = pdfkit.configuration(wkhtmltopdf='C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe')

#     try:
#         # Create a temporary file to store the PDF
#         with tempfile.NamedTemporaryFile(delete=False, mode='w+b', suffix='.pdf') as temp_file:
#             temp_file_path = temp_file.name

#             # Convert the HTML to PDF and write to the temporary file
#             pdfkit.from_string(html, temp_file_path, configuration=config)

#             # Ensure that the file is closed before trying to read it
#             temp_file.close()

#             # Open the generated PDF file in read mode
#             with open(temp_file_path, 'rb') as pdf_file:
#                 response = HttpResponse(pdf_file.read(), content_type='application/pdf')
#                 response['Content-Disposition'] = f'attachment; filename="{resume.full_name}_Resume.pdf"'

#             # Clean up the temporary file after use
#             os.remove(temp_file_path)

#     except Exception as e:
#         return HttpResponse(f"Error generating PDF: {str(e)}", status=500)

#     return response
try:
    from weasyprint import HTML
except OSError:
    HTML = None

from django.template.loader import render_to_string
from django.http import HttpResponse
from django.shortcuts import get_object_or_404


def download_resume(request, resume_id):
    resume = get_object_or_404(CV, id=resume_id)

    if HTML is None:
        return HttpResponse(
            "Resume PDF generation is unavailable on this server.",
            status=503,
        )

    context = {
        "resume": resume,
        "work_experiences": resume.work_experiences.all(),
        "educations": resume.resume_educations.all(),
        "certifications": resume.resume_certifications.all(),
        "languages": resume.resume_languages.all(),
        "projects": resume.resume_projects.all(),
    }

    html_string = render_to_string('resume_pdf_template.html', context)
    pdf_file = HTML(string=html_string).write_pdf()

    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{resume.full_name}_Resume.pdf"'
    return response
import re

def strip_markdown(text):
    return re.sub(r"\*\*(.*?)\*\*", r"\1", text)
import re

def clean_mcq_text(text):
    if not text:
        return ""
    # Remove bold (Markdown style)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    # Remove inline code markers
    text = re.sub(r"`(.*?)`", r"\1", text)
    return text.strip()

from .utils import *

def prepare_interview_questions(request, apply_id):
    application = get_object_or_404(Apply, id=apply_id)
    interview_questions = {}
    skills = []
    certifications = []
    experiences = []

    # Parse resume
    resume_file_path = application.resume.path
    parsed_data = parse_resume(resume_file_path)

    if parsed_data:
        raw_text = parsed_data["raw_text"]
        skills = extract_skills_from_text(raw_text)
        certifications = extract_certifications(raw_text)
        experiences = extract_experience(raw_text)

        if skills:
            for skill in skills:
                existing = InterviewQuestion.objects.filter(apply=application, skill=skill)
                if existing.exists():
                    interview_questions[skill] = existing
                else:
                    mcqs = fetch_interview_questions_mcq(skill, certifications)
                    if isinstance(mcqs[0], dict):  # valid MCQ structure

                        print(f"\n==== {skill.upper()} MCQs ====")
                        saved_questions = []

                        for i, q in enumerate(mcqs, start=1):
                            full_question = q["question"]

                            # Clean the question: remove topic/title prefix before ' - '
                            if " - " in full_question:
                                question_text = full_question.split(" - ", 1)[1].strip()
                            else:
                                question_text = full_question.strip()

        

                            # Save the cleaned question to DB
                            saved = InterviewQuestion.objects.create(
                                apply=application,
                                skill=skill,
                                question_text = strip_markdown(q['question']),
                                choice_a=clean_mcq_text(q["A"]),
                                choice_b=clean_mcq_text(q["B"]),
                                choice_c=clean_mcq_text(q["C"]),
                                choice_d=clean_mcq_text(q["D"]),
                                correct_answer=clean_mcq_text(q["correct"])
                            )
                            saved_questions.append(saved)
                            print(saved)

                        interview_questions[skill] = saved_questions
    else:
        parsed_data = {"error": "Resume parsing failed."}

    return render(request, 'prepare_questions.html', {
        'application': application,
        'parsed_data': parsed_data,
        'interview_questions': interview_questions,
        'skills': skills,
        'certifications': certifications,
        'experiences': experiences
    })

from django.shortcuts import render, get_object_or_404, redirect
from .models import Apply, InterviewQuestion, InterviewResponse, Candidate
from django.contrib import messages

def attend_exam(request, apply_id):
    if 'email' not in request.session:
        return redirect('loginuser')
    
    user = get_object_or_404(Login, email=request.session['email'])
    candidate = get_object_or_404(Candidate, loginid=user)
    apply = get_object_or_404(Apply, id=apply_id, loginid=user)

    if apply.exam_attended:
        messages.warning(request, "You have already attended the exam.")
        return redirect('applylist')

    questions = InterviewQuestion.objects.filter(apply=apply)
    return render(request, 'attend_exam.html', {
        'apply': apply,
        'questions': questions
    })
def submit_questions(request, applicant_id):
    apply = get_object_or_404(Apply, id=applicant_id)

    if apply.status != 1:
        messages.error(request, "Only accepted candidates can be assigned questions.")
        return redirect('applicantsview', vacancy_id=apply.vacancyid.id)

    if not InterviewQuestion.objects.filter(apply=apply).exists():
        messages.error(request, "No questions available to submit.")
        return redirect('applicantsview', vacancy_id=apply.vacancyid.id)

    apply.questions_submitted = True
    apply.save()

    messages.success(request, "Questions submitted successfully.")
    return redirect('applicantsview', vacancy_id=apply.vacancyid.id)


def submit_exam(request, apply_id):
    if request.method != 'POST':
        return redirect('applylist')

    user = get_object_or_404(Login, email=request.session['email'])
    candidate = get_object_or_404(Candidate, loginid=user)
    apply = get_object_or_404(Apply, id=apply_id, loginid=user)

    # Prevent duplicate submissions
    if apply.exam_attended:
        messages.warning(request, "You've already submitted the exam.")
        return redirect('applylist')

    questions = InterviewQuestion.objects.filter(apply=apply)
    correct_count = 0
    total = questions.count()

    for question in questions:
        field_name = f'question_{question.id}'
        selected = request.POST.get(field_name)

        if selected:  # Check if answer exists
            existing_response = InterviewResponse.objects.filter(
            user=candidate,
            apply=apply,
            question=question
        ).first()

        if not existing_response:
            InterviewResponse.objects.create(
                user=candidate,
                apply=apply,
                question=question,
                selected_answer=selected
            )

            if selected == question.correct_answer:
                correct_count += 1

   
    apply.exam_score = correct_count
    apply.exam_attended = True
    apply.save()

    return render(request, 'result.html', {
        'score': correct_count,
        'total': total
    })




def view_result(request, apply_id):
    if 'email' not in request.session:
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    apply = get_object_or_404(Apply, id=apply_id, loginid=login)

    if not apply.exam_attended:
        return render(request, 'result.html', {
            'message': "❌ You haven't attended the exam yet."
        })

    # ✅ Correct decision logic
    if apply.exam_selection_status == 1:
        status = "Selected"
    elif apply.exam_selection_status == 2:
        status = "Rejected"
    else:
        status = "Pending Review"

    interview = None
    if status == "Selected":
        interview = InterviewSchedule.objects.filter(applyid=apply).first()

    return render(request, 'view_result.html', {
        'score': apply.exam_score or 0,
        'total': apply.interviewquestion_set.count(),
        'status': status,
        'interview': interview
    })

def interview_schedule_view(request, apply_id):
    if 'email' not in request.session:
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    candidate = get_object_or_404(Candidate, loginid=login)
    apply = get_object_or_404(Apply, id=apply_id, loginid=login)

    if apply.status != 1:
        return render(request, 'interview_schedule.html', {
            'message': "❌ You are not selected for the interview."
        })

    # Get interview scheduled for this user (loginid)
    interview = InterviewSchedule.objects.filter(loginid=login).first()

    if not interview:
        return render(request, 'interview_schedule.html', {
            'message': "📭 Interview not scheduled yet."
        })

    return render(request, 'interview_schedule.html', {
        'interview': interview
    })

def resultlist(request, vacancy_id):
    if 'email' not in request.session:
        return redirect('loginuser')

    login = get_object_or_404(Login, email=request.session['email'])
    vacancy = get_object_or_404(Vacancy, id=vacancy_id, loginid=login)

    applicants = Apply.objects.filter(vacancyid=vacancy, exam_attended=True).select_related('loginid__candidate')

    return render(request, 'resultlist.html', {
        'vacancy': vacancy,
        'applicants': applicants,
    })
def mark_selected(request, apply_id):
    apply = get_object_or_404(Apply, id=apply_id)
    apply.exam_selection_status = 1  # Selected
    apply.save()
    messages.success(request, "Candidate marked as selected.")
    return redirect('resultlist', vacancy_id=apply.vacancyid.id)


def mark_rejected(request, apply_id):
    apply = get_object_or_404(Apply, id=apply_id)
    apply.exam_selection_status = 2  # Rejected
    apply.save()
    messages.success(request, "Candidate marked as rejected.")
    return redirect('resultlist', vacancy_id=apply.vacancyid.id)




#to suggest vacancies
def suggested_vacancies(request):
    if 'email' not in request.session:
        return redirect('loginuser')

    try:
        email = request.session['email']
        login_obj = Login.objects.get(email=email)
        candidate = Candidate.objects.get(loginid=login_obj)

        qualification = candidate.qualification.lower()
        request.session['qualification'] = qualification  # 👈 Add this

        vacancies = Vacancy.objects.filter(
            job_name__icontains=qualification
        ) | Vacancy.objects.filter(
            job_description__icontains=qualification
        )
        vacancies = vacancies.distinct()
    except (Login.DoesNotExist, Candidate.DoesNotExist):
        vacancies = []

    return render(request, 'suggested_vacancies.html', {
        'vacancies': vacancies
    })
