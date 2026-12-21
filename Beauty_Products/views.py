from django.shortcuts import render
import resend
from django.conf import settings
from datetime import date,datetime

# Create your views here.

from django.http import HttpResponse,JsonResponse
import MySQLdb

def home(request):
    return render(request,'app1/index.html')

def create_table(request):

    try:
        con = MySQLdb.connect(user='root',host='localhost',password='root@root',database='my_data')
        cursor = con.cursor()

        sql = "create table if not exists Beauty_Parlour(Cus_Name varchar(50),Mobile varchar(15),Email varchar(50),Beauty_Service varchar(100),Booking_Date varchar(50),Booking_Time varchar(50))"
        cursor.execute(sql)
        con.commit()
        cursor.close()
        con.close()

        return HttpResponse("Table created successfully...!")
    
    except Exception as m:
        return HttpResponse(f"Exception {m}")




def Book_Appointment(request):

    if request.method == 'POST':
        try:
            con = MySQLdb.connect(user='root',host='localhost',password='root@root',database='my_data')
            cursor = con.cursor()

            Cus_Name = request.POST.get('Cus_Name')
            Mobile = request.POST.get('Mobile')
            Email = request.POST.get('Email')
            Beauty_Service = request.POST.get('Beauty_Service')
            Booking_Date = request.POST.get('Booking_Date')
            Booking_Time = request.POST.get('Booking_Time')

            sql = "insert into Beauty_Parlour values(%s,%s,%s,%s,%s,%s)"
            values = (Cus_Name, Mobile, Email, Beauty_Service, Booking_Date, Booking_Time)

            cursor.execute(sql, values)
            con.commit()
            cursor.close()
            con.close()


            try:
                resend.api_key = settings.RESEND_API_KEY

                params = {
                    "from": settings.RESEND_FROM_EMAIL,
                    "to": [Email],
                    "subject": "Beauty Parlour - Appointment Confirmation",
                    "html": f"""
                        <div style="font-family: Arial; padding: 20px;">
                            <h2 style="color: green;">
                                Appointment Confirmed!
                            </h2>

                            <p>Hello {Cus_Name},</p>

                            <p>Your beauty appointment has been successfully booked.</p>

                            <p><b>Customer Name:</b> {Cus_Name}</p>
                            <p><b>Beauty Service:</b> {Beauty_Service}</p>
                            <p><b>Booking Date:</b> {Booking_Date}</p>
                            <p><b>Booking Time:</b> {Booking_Time}</p>

                            <h3 style="color: green;">
                                Thank you for choosing our Beauty Parlour!
                            </h3>
                        </div>
                    """
                }

                resend.Emails.send(params)

            except Exception as email_error:
                print("Email sending failed:", email_error)

            return JsonResponse({
                'success': True,
                'message': 'Appointment booked successfully!'
            })

        except Exception as m:
            return HttpResponse(f"Booking Error: {m}")

    return HttpResponse("Invalid request")



def dashboard(request):

    try:
        con = MySQLdb.connect(user='root',host='localhost',password='root@root',database='my_data')

        cursor = con.cursor()

        cursor.execute("SELECT * FROM Beauty_Parlour")
        appointments = cursor.fetchall()

        total_appointments = len(appointments)

        today = date.today().strftime('%Y-%m-%d')

        today_appointments = sum(
            1 for appointment in appointments
            if str(appointment[4]) == today
        )

        total_services = len(set(
            appointment[3] for appointment in appointments
            if appointment[3]
        ))

        cursor.close()
        con.close()

        formatted_appointments = []

        for appointment in appointments:
            appointment = list(appointment)
            appointment[5] = datetime.strptime(
                str(appointment[5]), '%H:%M'
            ).strftime('%I:%M %p')

            formatted_appointments.append(appointment)

        context = {
            'appointments': formatted_appointments,
            'total_appointments': total_appointments,
            'today_appointments': today_appointments,
            'total_services': total_services
        }

        return render(request, 'app1/dashboard.html', context)

    except Exception as m:
        return HttpResponse(f"Dashboard Error: {m}")