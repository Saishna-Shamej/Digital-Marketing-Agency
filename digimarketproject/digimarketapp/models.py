from django.db import models

# Create your models here.

class LogRegister_Details(models.Model):
    log_username = models.CharField(max_length=255, default='',null=True, blank=True)
    log_password = models.CharField(max_length=255, default='',null=True, blank=True)
    log_date = models.DateField(auto_now_add=True, null=True)
    log_time = models.TimeField(auto_now_add=True, null=True)
    position = models.CharField(max_length=255, default='',null=True, blank=True)
    is_staff = models.IntegerField(default=0)
    active_status = models.IntegerField(default=0)
    
class BusinessRegister_Details(models.Model):
    log_id = models.ForeignKey(LogRegister_Details, on_delete=models.CASCADE, null=True, default="")
    # distributor_id = models.ForeignKey(DistributorRegister_Details, on_delete=models.CASCADE, null=True, default="")
    owner_fname = models.CharField(max_length=255, default="", null=True, blank=True)
    owner_lname = models.CharField(max_length=255, default="", null=True, blank=True)
    company_name=models.CharField(max_length=255, default='', null=True, blank=True)
    contact_no= models.CharField(max_length=255, default='', null=True, blank=True)
    company_email = models.EmailField(max_length=255, default='email@gmail.com')
    company_image = models.FileField(upload_to='profiles', default='')
    company_website = models.CharField(max_length=255, default='', null=True, blank=True)
    company_address1 = models.CharField(max_length=255, default="", null=True, blank=True)
    company_address2 = models.CharField(max_length=255, default='', null=True, blank=True)
    company_address3 = models.CharField(max_length=255, default="", null=True, blank=True)
    company_pin = models.CharField(max_length=50, default="", null=True, blank=True)
    company_location = models.CharField(max_length=150, default="", null=True,blank=True)
    company_district = models.CharField(max_length=150, default='', null=True, blank=True)
    company_state = models.CharField(max_length=150, default='', null=True, blank=True)
    company_active_status = models. IntegerField(default=0)
    reg_date = models.DateField(auto_now_add=True,null=True)
    company_identify_Id = models.CharField(max_length=150, default='COMID001', blank=False,null=False)
    
class DepartmentRegister_details(models.Model):
    brd_id = models.ForeignKey(BusinessRegister_Details, on_delete=models.CASCADE, null=True, default="")
    dept_name = models.CharField(max_length=255, default="", null=True, blank=True)
    dept_active_status = models.IntegerField(default=0)
    dept_content = models.TextField(default="", null=True, blank=True)
    dept_reg_date = models.DateField(auto_now_add=True,null=True)
    
class DesignationRegister_details(models.Model):
    DASHBOARD_CHOICES = [
        ("Digital Marketing Head", "Digital Marketing Head"),
        ("Data Manager", "Data Manager"),
        ("Team Lead", "Team Lead"),
        ("Executive", "Executive"),
        ("HR / Telecaller", "HR / Telecaller"),
    ]
    desig_brd_id = models.ForeignKey(BusinessRegister_Details, on_delete=models.CASCADE, null=True, default="")
    dept_id = models.ForeignKey(DepartmentRegister_details, on_delete=models.CASCADE, null=True, default="")
    dashboard = models.CharField(max_length=255, choices=DASHBOARD_CHOICES, default="")
    desig_name = models.CharField(max_length=255, default="", null=True, blank=True)
    desig_active_status = models.IntegerField(default=0)
    desig_content = models.TextField(default="", null=True, blank=True)
    desig_reg_date = models.DateField(auto_now_add=True,null=True)
    
class EmployeeRegister_Details(models.Model):
    logreg_id= models.ForeignKey(LogRegister_Details, on_delete=models.CASCADE, null=True, default="")
    emp_comp_id = models.ForeignKey(BusinessRegister_Details, on_delete=models.CASCADE, null=True, default="")
    emp_department_id = models.ForeignKey (DepartmentRegister_details, on_delete=models. CASCADE, null=True, default="")
    emp_designation_id = models.ForeignKey(DesignationRegister_details, on_delete=models.CASCADE, null=True, default="")
    emp_name = models.CharField(max_length=255, default="", null=True, blank=True)
    emp_regId = models.CharField(max_length=255,default="",null=True, blank=True) 
    emp_contact_no = models.CharField(max_length=255,default="", null=True, blank=True)
    emp_email = models.EmailField(max_length=255,default='email@gmail.com')
    emp_profile = models. ImageField(upload_to='profiles', default='')
    emp_file = models.FileField(upload_to='employee_files', default="")
    emp_address1 = models.CharField(max_length=255, default="", null=True, blank=True)
    emp_address2 = models.CharField(max_length=255,default="", null=True, blank=True)
    emp_address3 = models.CharField(max_length=255, default="", null=True, blank=True) 
    emp_pin = models.CharField(max_length=50, default="", null=True, blank=True)
    emp_location = models.CharField(max_length=150, default="", null=True, blank=True) 
    emp_district = models.CharField(max_length=150, default='', null=True, blank=True)
    emp_state = models.CharField(max_length=150, default="", null=True, blank=True)
    emp_active_status = models. IntegerField(default=0)
    emp_verify_status = models. IntegerField(default=0)
    emp_reg_date = models.DateField(auto_now_add=True,null=True) 
    
class Notification(models.Model):
    emp_id = models.ForeignKey(EmployeeRegister_Details, on_delete=models.CASCADE, null=True, default="")
    notific_head = models.CharField(max_length=255,default="",null=True,blank=True)
    notific_content = models.TextField(default="",null=True,blank=True)
    notific_time = models.TimeField(auto_now_add=True,null=True,blank=True)
    notific_status = models.IntegerField(default=0)
    notific_date = models.DateField(auto_now=True,null=True)