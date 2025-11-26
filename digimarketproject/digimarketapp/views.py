from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password,check_password
from django.contrib.auth.decorators import login_required
from .models import *
import re
from itertools import groupby
from operator import attrgetter
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json
from django import template
import os


def home(request):
    return render(request,'home.html')

def home(request):
    business = None
    if request.session.get("log_id"):  
        business = BusinessRegister_Details.objects.filter(id=request.session["log_id"]).first()

    return render(request, "home.html", {
        "business": business
    })

def business_register(request):
    if request.method == "POST":

        # --------------------------
        # 1️⃣ Collect Form Data (MATCH HTML)
        # --------------------------
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        company_name = request.POST.get("company_name")
        company_id = request.POST.get("company_id")
        contact = request.POST.get("contact")
        email = request.POST.get("email")
        location = request.POST.get("location")
        website_url = request.POST.get("website_url")
        username = request.POST.get("username")
        password = request.POST.get("password")

        # --------------------------
        # 2️⃣ CREATE Login Entry
        # --------------------------
        log_data = LogRegister_Details.objects.create(
            log_username=username,
            log_password=make_password(password),  # hashed password
            position="Admin",
            is_staff=0,
            active_status=1
        )

        # --------------------------
        # 3️⃣ CREATE Business Register Entry
        # --------------------------
        BusinessRegister_Details.objects.create(
            log_id=log_data,
            owner_fname=first_name,
            owner_lname=last_name,
            company_name=company_name,
            company_identify_Id=company_id,
            contact_no=contact,
            company_email=email,
            company_website=website_url,
            company_location=location,
            company_active_status=1
        )

        messages.success(request, "Business Registered Successfully!")
        return redirect("login")

    return render(request, "business_register.html")


def employee_register(request):
    departments = DepartmentRegister_details.objects.all()
    designations = DesignationRegister_details.objects.all()

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        company_id = request.POST.get("company_id")  # This is the company_identify_Id entered
        department_id = request.POST.get("department")
        designation_id = request.POST.get("designation")
        employee_name = request.POST.get("employee_name")
        contact_no = request.POST.get("contact_no")
        email = request.POST.get("email")

        # Duplicate check
        if LogRegister_Details.objects.filter(log_username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("employee_register")

        # Fetch company by the entered company_identify_Id
        try:
            company = BusinessRegister_Details.objects.get(company_identify_Id=company_id)
        except BusinessRegister_Details.DoesNotExist:
            messages.error(request, "Invalid Company ID.")
            return redirect("employee_register")

        # Fetch designation object to get its name
        try:
            designation = DesignationRegister_details.objects.get(id=designation_id)
        except DesignationRegister_details.DoesNotExist:
            messages.error(request, "Invalid Designation selected.")
            return redirect("employee_register")

        # Save login entry with position = designation name
        login_data = LogRegister_Details.objects.create(
            log_username=username,
            log_password=make_password(password),
            position=designation.desig_name,  # Save designation as position
            active_status=0  # Not active yet
        )

        # Save employee
        emp = EmployeeRegister_Details.objects.create(
            logreg_id=login_data,
            emp_comp_id=company,   # ForeignKey, assign object
            emp_department_id_id=department_id,
            emp_designation_id=designation,
            emp_name=employee_name,
            emp_contact_no=contact_no,
            emp_email=email,
            emp_active_status=0,
            emp_verify_status=0
        )

        # Notify admin (optional)
        Notification.objects.create(
            emp_id=emp,
            notific_head="New Employee Registration",
            notific_content=f"{emp.emp_name} has registered and awaiting approval."
        )

        messages.success(request, "Registration successful! Wait for admin approval.")
        return redirect("login")

    return render(request, "employee_register.html", {
        "departments": departments,
        "designations": designations,
    })



def login(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        if not username or not password:
            messages.error(request, "Username and password are required")
            return render(request, "login.html")

        # Check if user exists
        user = LogRegister_Details.objects.filter(
            log_username=username,
            active_status=1
        ).first()

        if not user:
            messages.error(request, "Invalid username or password")
            return render(request, "login.html")

        # Check password
        if not check_password(password, user.log_password):
            messages.error(request, "Invalid username or password")
            return render(request, "login.html")

        # Save session
        request.session["log_id"] = user.id
        request.session["username"] = user.log_username
        request.session["position"] = user.position

        # If admin/business user, redirect to business home
        if user.position.lower() == "admin":
            return redirect("business_home")

        # Employee positions mapping
        employee_dashboards = {
            "digital marketing head": "dmh_dashboard",
            "data manager": "dm_dashboard",
            "team lead": "tl_dashboard",
            "executive": "exe_dashboard",
            "hr / telecaller": "hr_tele_dashboard",
        }

        # Redirect employees based on position
        pos_lower = user.position.lower() if user.position else ""
        dashboard_url = employee_dashboards.get(pos_lower)

        if dashboard_url:
            return redirect(dashboard_url)

        # Fallback: if position not mapped, go to business_home
        return redirect("business_home")

    return render(request, "login.html")



# @login_required(login_url='login')
def business_home(request):
    business = None
    position = None
    total_departments = 0
    total_employees = 0

    log_id = request.session.get("log_id")
    if log_id:
        business = BusinessRegister_Details.objects.filter(log_id=log_id).first()

        if business:
            # Get position details
            if business.log_id:
                position = business.log_id.position

            # Calculate totals
            total_departments = DepartmentRegister_details.objects.filter(
                brd_id=business, dept_active_status=1
            ).count()

            total_employees = EmployeeRegister_Details.objects.filter(
                emp_comp_id=business, emp_active_status=1
            ).count()

    return render(request, "businesshome.html", {
        "business": business,
        "position": position,
        "total_departments": total_departments,
        "total_employees": total_employees,
    })


def department(request):
    business = None
    position = None
    log_id = request.session.get("log_id")
    
    if log_id:
        business = BusinessRegister_Details.objects.filter(log_id=log_id).first()

        if business and business.log_id:
            position = business.log_id.position
    
    if request.method == "POST" and request.headers.get("x-requested-with") == "XMLHttpRequest":
        dept_name = request.POST.get("dept_name")
        dept_content = request.POST.get("dept_content")

        if not business:
            return JsonResponse({"success": False, "error": "Business not found"}, status=400)
        
        if DepartmentRegister_details.objects.filter(dept_name__iexact=dept_name, brd_id=business).exists():
            return JsonResponse({
            "success": False,
            "message": "Department already exists for your business!"
        })

        # add department with business reference
        new_dept = DepartmentRegister_details.objects.create(
            brd_id=business,  
            dept_name=dept_name,
            dept_content=dept_content,
            dept_active_status=1
        )

        return JsonResponse({
            "success": True,
            "id": new_dept.id,
            "dept_name": new_dept.dept_name,
            "dept_content": new_dept.dept_content, 
            "dept_reg_date": new_dept.dept_reg_date.strftime("%b. %d, %Y"),
            "dept_active_status": new_dept.dept_active_status,
        })

    # Only show departments of this business
    departments = DepartmentRegister_details.objects.filter(brd_id=business)

    return render(request, 'department.html', {
        "business": business,
        "position": position,
        "departments": departments
    })
    
@require_POST
def update_department(request):
    log_id = request.session.get("log_id")
    business = BusinessRegister_Details.objects.filter(log_id=log_id).first()
    
    if request.headers.get("x-requested-with") != "XMLHttpRequest":
        return JsonResponse({"success": False, "error": "Invalid request"}, status=400)

    dept_id = request.POST.get("id")
    dept_name = request.POST.get("dept_name")
    dept_content = request.POST.get("dept_content")

    if not dept_id:
        return JsonResponse({"success": False, "error": "Missing department ID"}, status=400)

    if not business:
        return JsonResponse({"success": False, "error": "Business not found"}, status=400)

    try:
        dept = DepartmentRegister_details.objects.get(id=dept_id, brd_id=business)
        dept.dept_name = dept_name
        dept.dept_content = dept_content
        dept.save()

        return JsonResponse({
            "success": True,
            "edit": True,
            "message": "Department updated successfully!",
            "dept_name": dept.dept_name,
            "dept_content": dept.dept_content,
        })

    except DepartmentRegister_details.DoesNotExist:
        return JsonResponse({"success": False, "error": "Department not found"}, status=404)
    
@csrf_exempt
def delete_department(request):
    if request.method == "POST" and request.headers.get("x-requested-with") == "XMLHttpRequest":
        try:
            data = json.loads(request.body)
            dept_id = data.get("id")

            department = DepartmentRegister_details.objects.filter(id=dept_id).first()
            if not department:
                return JsonResponse({"success": False, "error": "Department not found"}, status=404)

            department.delete()
            return JsonResponse({"success": True})
        
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse({"success": False, "error": "Invalid request"}, status=400)
    
def designation(request):
    business = None
    position = None
    log_id = request.session.get("log_id")

    if log_id:
        business = BusinessRegister_Details.objects.filter(log_id=log_id).first()
        if business and business.log_id:
            position = business.log_id.position

    if request.method == "POST" and request.headers.get("x-requested-with") == "XMLHttpRequest":
        dept_id = request.POST.get("dept_id")
        dashboard = request.POST.get("dashboard")
        desig_name = request.POST.get("desig_name")
        desig_content = request.POST.get("desig_content")

        department = DepartmentRegister_details.objects.filter(id=dept_id).first()

        new_desig = DesignationRegister_details.objects.create(
            desig_brd_id=business,
            dept_id=department,
            dashboard=dashboard,
            desig_name=desig_name,
            desig_content=desig_content,
            desig_active_status=1
        )

        return JsonResponse({
            "success": True,
            "id": new_desig.id,
            "dept_name": department.dept_name,
            "dept_id": department.id,             
            "desig_name": new_desig.desig_name,
            "dashboard": new_desig.dashboard,     # 👈 Add this
            "desig_content": new_desig.desig_content,  # 👈 Add this
            "desig_reg_date": new_desig.desig_reg_date.strftime("%b. %d, %Y"),
        })


    designations = DesignationRegister_details.objects.filter(desig_brd_id=business).order_by('dept_id')

    grouped_designations = []
    for dept, items in groupby(designations, key=attrgetter('dept_id')):
        grouped_designations.append({
            "department": dept,
            "department_name": dept.dept_name,
            "designations": list(items)
        })

    return render(request, "designation.html", {
        "business": business,
        "position": position,
        "departments": DepartmentRegister_details.objects.filter(
            dept_active_status=1,
            brd_id=business
        ),
        "grouped_designations": grouped_designations,
        "DASHBOARD_CHOICES": DesignationRegister_details.DASHBOARD_CHOICES,
    })


    
    
    
@csrf_exempt
def update_designation(request):
    if request.method == "POST" and request.headers.get("x-requested-with") == "XMLHttpRequest":
        desig_id = request.POST.get("id")
        dept_id = request.POST.get("department")
        desig_name = request.POST.get("designation")
        dashboard = request.POST.get("dashboard")
        description = request.POST.get("description")

        try:
            desig = DesignationRegister_details.objects.get(id=desig_id)

            desig.dept_id = DepartmentRegister_details.objects.get(id=dept_id)
            desig.desig_name = desig_name
            desig.dashboard = dashboard
            desig.desig_content = description
            desig.save()

            return JsonResponse({"success": True})
        except DesignationRegister_details.DoesNotExist:
            return JsonResponse({"success": False, "error": "Designation not found"})

    return JsonResponse({"success": False})



@csrf_exempt
def delete_designation(request):
    if request.method == "POST" and request.headers.get("x-requested-with") == "XMLHttpRequest":
        data = json.loads(request.body)
        desig_id = data.get("id")

        try:
            designation = DesignationRegister_details.objects.get(id=desig_id)
            designation.delete()
            return JsonResponse({"success": True})
        except DesignationRegister_details.DoesNotExist:
            return JsonResponse({"success": False})

    return JsonResponse({"success": False})



def logout_view(request):
    request.session.flush()     # clear session
    return redirect('home') 

def settingsPage(request):
    business = None
    position = None

    log_id = request.session.get("log_id")
    if log_id:
        business = BusinessRegister_Details.objects.filter(log_id=log_id).first()
        if business and business.log_id:
            position = business.log_id.position
            
    return render(request,'settings.html',{
            "business": business,
            "position": position
        })

def save_settings(request):
    
    if not request.session.get("log_id"):
        return JsonResponse({"success": False, "error": "Session expired"})

    # Get business using log_id stored in session
    business = BusinessRegister_Details.objects.filter(log_id=request.session["log_id"]).first()

    if not business:
        return JsonResponse({"success": False, "error": "Business not found"})

    if request.method == "POST":
        business.company_name = request.POST.get("company_name")
        business.owner_fname = request.POST.get("owner_fname")
        business.owner_lname = request.POST.get("owner_lname")
        business.contact_no = request.POST.get("phone")
        business.company_email = request.POST.get("email")
        business.company_address1 = request.POST.get("address1")
        business.company_address2 = request.POST.get("address2")
        business.company_address3 = request.POST.get("address3")
        business.company_pin = request.POST.get("pincode")
        business.company_location = request.POST.get("location")
        business.company_district = request.POST.get("district")
        business.company_state = request.POST.get("state")
        business.company_website = request.POST.get("website")

        # Image Upload
        if request.FILES.get("profile_image"):
            business.company_image = request.FILES["profile_image"]

        business.save()

        return JsonResponse({
            "success": True,
            "owner_fname": business.owner_fname,
            "owner_lname": business.owner_lname,
            "email": business.company_email,
            "phone": business.contact_no,
            "profile_image": business.company_image.url if business.company_image else "",
        })


def check_company_id(request):
    company_id = request.GET.get("company_identify_Id", "").strip()
    exists = BusinessRegister_Details.objects.filter(company_identify_Id=company_id).exists()
    return JsonResponse({"exists": exists})

def check_phone(request):
    phone = request.GET.get("contact_no", "").strip()  # Change here
    exists = (
        BusinessRegister_Details.objects.filter(contact_no=phone).exists() or
        EmployeeRegister_Details.objects.filter(emp_contact_no=phone).exists()
    )
    return JsonResponse({"exists": exists})


def check_email(request):
    email = request.GET.get("email", "").strip()  # email is fine
    exists = (
        BusinessRegister_Details.objects.filter(company_email=email).exists() or
        EmployeeRegister_Details.objects.filter(emp_email=email).exists()
    )
    return JsonResponse({"exists": exists})




def get_departments(request, company_id):
    departments = DepartmentRegister_details.objects.filter(
        brd_id__company_identify_Id=company_id
    )
    data = [{"id": dept.id, "name": dept.dept_name} for dept in departments]
    return JsonResponse({"departments": data})



def get_designations(request, department_id):
    designations = DesignationRegister_details.objects.filter(
        dept_id_id=department_id
    )
    data = [{"id": desig.id, "name": desig.desig_name} for desig in designations]
    return JsonResponse({"designations": data})


def get_notifications(request):
    user_id = request.session.get('log_id')
    if not user_id:
        return JsonResponse({"notifications": [], "unread_count": 0})

    # Fetch company of this admin
    try:
        company = BusinessRegister_Details.objects.get(log_id=user_id)
    except BusinessRegister_Details.DoesNotExist:
        return JsonResponse({"notifications": [], "unread_count": 0})

    # Filter notifications for this company all unread

    all_notifications = Notification.objects.filter(
        emp_id__emp_comp_id=company,
        notific_status=0  # 👈 Only unread notifications
    ).order_by('-notific_date', '-notific_time')


    # Take latest 10 notifications
    notifications = all_notifications[:10]

    # Count unread notifications
    unread_count = all_notifications.filter(notific_status=0).count()

  
    data = [{
        "id": n.id,  
        "head": n.notific_head,
        "content": n.notific_content,
        "date": n.notific_date.strftime("%d-%m-%Y"),
        "time": n.notific_time.strftime("%H:%M")
    } for n in notifications]

    return JsonResponse({"notifications": data, "unread_count": unread_count})


@csrf_exempt
def mark_notification_read(request):
    try:
        if request.method == "POST":
            data = json.loads(request.body)
            notif_id = data.get("id")  # Read JSON ID
        else:
            notif_id = request.GET.get("id")  # fallback

        notif = Notification.objects.get(id=notif_id)
        notif.notific_status = 1
        notif.save()
        return JsonResponse({"success": True})

    except Notification.DoesNotExist:
        return JsonResponse({"success": False, "error": "Notification not found"})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


def login_request_view(request):
    business = None
    position = None
    
    log_id = request.session.get("log_id")
    if log_id:
        business = BusinessRegister_Details.objects.filter(log_id=log_id).first()
        if business and business.log_id:
            position = business.log_id.position
    
    # Handle approve/reject POST
    if request.method == "POST":
        emp_id = request.POST.get("emp_id")
        action = request.POST.get("action")
        emp = get_object_or_404(EmployeeRegister_Details, id=emp_id, emp_comp_id=business)

        if action == "approve":
            emp.emp_active_status = 1
            emp.emp_verify_status = 1
            emp.save()
            if emp.logreg_id:
                emp.logreg_id.active_status = 1
                emp.logreg_id.save()
            messages.success(request, f"{emp.emp_name} has been approved.")
        elif action == "reject":
            emp.emp_verify_status = -1
            emp.save()
            messages.info(request, f"{emp.emp_name} has been rejected.")

        return redirect('login_request')

    # Show pending employees
    employees = EmployeeRegister_Details.objects.filter(
        emp_verify_status=0,  # pending only
        emp_active_status=0,
        emp_comp_id=business
    )


    context = {
        'employees': employees,
        'business': business,
        'position': position,
    }
    return render(request, "login_request.html", context)


def login_request_ajax(request):
    if request.method == "POST" and request.headers.get('X-Requested-With') == 'XMLHttpRequest':

        # 🔹 Retrieve business from session
        log_id = request.session.get("log_id")
        business = None
        if log_id:
            business = BusinessRegister_Details.objects.filter(log_id=log_id).first()

        if not business:
            return JsonResponse({"status": "error", "message": "Business not found."})

        emp_id = request.POST.get("emp_id")
        action = request.POST.get("action")

        # 🔹 Filter employee under this business only
        emp = EmployeeRegister_Details.objects.filter(id=emp_id, emp_comp_id=business).first()

        if not emp:
            return JsonResponse({"status": "error", "message": "Employee not found or mismatched business."})

        if action == "approve":
            emp.emp_active_status = 1
            emp.emp_verify_status = 1
            emp.save()

            if emp.logreg_id:
                emp.logreg_id.active_status = 1
                emp.logreg_id.save()

            return JsonResponse({"status": "success", "message": f"{emp.emp_name} approved."})

        elif action == "reject":
            emp.emp_active_status = 0
            emp.emp_verify_status = -1
            emp.save()

            if emp.logreg_id:
                emp.logreg_id.active_status = 0
                emp.logreg_id.save()

            return JsonResponse({"status": "success", "message": f"{emp.emp_name} rejected."})

        return JsonResponse({"status": "error", "message": "Invalid action."})

    return JsonResponse({"status": "error", "message": "Invalid request."})






def employee_settings(request):
    employee = None
    position = None

    log_id = request.session.get("log_id")
    if log_id:
        # Get current logged-in employee
        employee = EmployeeRegister_Details.objects.filter(
            logreg_id=log_id, emp_active_status=1
        ).first()
        if employee:
            position = employee.emp_designation_id.desig_name if employee.emp_designation_id else None

    emp_id = request.session.get("emp_id")
    employees = EmployeeRegister_Details.objects.filter(id=emp_id).first() if emp_id else None

    
    if employee.emp_file:
        resume_filename = os.path.basename(employee.emp_file.name)
    else:
        resume_filename = None

    context = {
        'employee': employee,
        'employees': employees,
        'position': position,
        "resume_filename": resume_filename,
    }
    return render(request, 'employee_settings.html', context)



def save_employee_settings(request):
    log_id = request.session.get("log_id")  # get from login session
    employee = EmployeeRegister_Details.objects.filter(logreg_id=log_id).first()
    if not employee:
        return JsonResponse({"success": False, "error": "Employee not found"})

    if request.method == "POST":
        employee.emp_name = request.POST.get("emp_name", employee.emp_name)
        employee.emp_email = request.POST.get("emp_email", employee.emp_email)
        employee.emp_contact_no = request.POST.get("emp_contact_no", employee.emp_contact_no)
        employee.emp_address1 = request.POST.get("address1", employee.emp_address1)
        employee.emp_address2 = request.POST.get("address2", employee.emp_address2)
        employee.emp_address3 = request.POST.get("address3", employee.emp_address3)
        employee.emp_pin = request.POST.get("pincode", employee.emp_pin)
        employee.emp_location = request.POST.get("location", employee.emp_location)
        employee.emp_district = request.POST.get("district", employee.emp_district)
        employee.emp_state = request.POST.get("state", employee.emp_state)

        # Save profile image if uploaded
        if request.FILES.get("profile_image"):
            employee.emp_profile = request.FILES.get("profile_image")

        # Save resume file if uploaded
        if request.FILES.get("resume"):
            employee.emp_file = request.FILES.get("resume")

        employee.save()

        return JsonResponse({
            "success": True,
            "emp_name": employee.emp_name,
            "emp_email": employee.emp_email,
            "emp_contact_no": employee.emp_contact_no,
            "profile_image": employee.emp_profile.url if employee.emp_profile else "",
            "resume_file": employee.emp_file.url if employee.emp_file else "",
        })



def employee_dashboard_redirect(request):
    """Redirect logged-in employee to their role-specific dashboard"""
    log_id = request.session.get("log_id")
    if not log_id:
        messages.error(request, "Please login first")
        return redirect("login")

    user = LogRegister_Details.objects.filter(id=log_id).first()
    if not user:
        return redirect("login")

    # Map positions to dashboard URLs
    dashboards = {
        "digital marketing head": "dmh_dashboard",
        "data manager": "dm_dashboard",
        "team lead": "tl_dashboard",
        "executive": "exe_dashboard",
        "hr / telecaller": "hr_tele_dashboard",
    }

    dashboard_name = dashboards.get(user.position.lower(), "business_home")
    return redirect(dashboard_name)


# data manager
def dm_dashboard(request):
    employee = None
    position = None

    log_id = request.session.get("log_id")
    if log_id:
        # Get employee based on log_id
        employee = EmployeeRegister_Details.objects.filter(logreg_id=log_id, emp_active_status=1).first()
        if employee:
            position = employee.emp_designation_id.desig_name if employee.emp_designation_id else None

    context = {
        'employee': employee,
        'position': position,
    }
    return render(request, "dm_dashboard.html", context)

# digital marketing head
def dmh_dashboard(request):
    employee = None
    position = None

    log_id = request.session.get("log_id")
    if log_id:
        employee = EmployeeRegister_Details.objects.filter(logreg_id=log_id, emp_active_status=1).first()
        if employee:
            position = employee.emp_designation_id.desig_name if employee.emp_designation_id else None

    context = {
        'employee': employee,
        'position': position,
    }
    return render(request, "dmh_dashboard.html", context)

# team lead
def tl_dashboard(request):
    employee = None
    position = None

    log_id = request.session.get("log_id")
    if log_id:
        employee = EmployeeRegister_Details.objects.filter(logreg_id=log_id, emp_active_status=1).first()
        if employee:
            position = employee.emp_designation_id.desig_name if employee.emp_designation_id else None

    context = {
        'employee': employee,
        'position': position,
    }
    return render(request, "tl_dashboard.html", context)


# executive
def exe_dashboard(request):
    employee = None
    position = None

    log_id = request.session.get("log_id")
    if log_id:
        employee = EmployeeRegister_Details.objects.filter(logreg_id=log_id, emp_active_status=1).first()
        if employee:
            position = employee.emp_designation_id.desig_name if employee.emp_designation_id else None

    context = {
        'employee': employee,
        'position': position,
    }
    return render(request, "exe_dashboard.html", context)


# hr/telecaller
def hr_tele_dashboard(request):
    employee = None
    position = None

    log_id = request.session.get("log_id")
    if log_id:
        employee = EmployeeRegister_Details.objects.filter(logreg_id=log_id, emp_active_status=1).first()
        if employee:
            position = employee.emp_designation_id.desig_name if employee.emp_designation_id else None

    context = {
        'employee': employee,
        'position': position,
    }
    return render(request, "hr_tele_dashboard.html", context)