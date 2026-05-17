# myapp/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest
from .models import SkillProfile, ExchangeRequest
from django.db import transaction
from .models import Profile
from django.http import HttpResponse
from reportlab.pdfgen import canvas

from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from reportlab.pdfgen import canvas

from .models import AssessmentResult, SkillProfile
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse



from django.contrib.auth.decorators import login_required


from .models import SkillProfile, Skill
from django.contrib.auth import login

# def register_view(request):
#     skills = Skill.objects.all()

#     if request.method == 'POST':
#         username = request.POST.get('username').strip()
#         email = request.POST.get('email').strip()
#         password = request.POST.get('password')
#         teach_skill_id = request.POST.get('teach_skill')
#         learn_skill_id = request.POST.get('learn_skill')

#         if User.objects.filter(username=username).exists():
#             messages.error(request, "Username already exists")
#             return redirect('register')

#         if User.objects.filter(email=email).exists():
#             messages.error(request, "Email already registered")
#             return redirect('register')

#         user = User.objects.create_user(
#             username=username,
#             email=email,
#             password=password
#         )

#         teach_skill = Skill.objects.get(id=teach_skill_id)
#         learn_skill = Skill.objects.get(id=learn_skill_id)

#         profile, created = SkillProfile.objects.get_or_create(user=user)
#         profile.teach_skills.add(teach_skill)
#         profile.learn_skills.add(learn_skill)

#         # Login automatically
#         login(request, user)

#         # Redirect to aptitude test
#         return redirect('take_test', skill_id=teach_skill.id)

#     return render(request, 'register.html', {'skills': skills})




from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from .models import SkillProfile

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        teach_skills = request.POST.get("teach_skills")
        learn_skills = request.POST.get("learn_skills")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists!")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
            
            
        )
        # Profile.objects.create(user=user)

        # ✅ FIXED PART
        profile, created = SkillProfile.objects.get_or_create(user=user)
        profile.teach_skills = teach_skills
        profile.learn_skills = learn_skills
        profile.save()

        messages.success(request, "Registration successful!")
        return redirect("login")

    return render(request, "register.html")
# def login_view(request):
#     if request.method == 'POST':
#         email = request.POST.get('email').strip()
#         password = request.POST.get('password')

#         try:
#             user_obj = User.objects.get(email=email)
#         except User.DoesNotExist:
#             messages.error(request, "Email not found.")
#             return redirect('login')

#         user = authenticate(username=user_obj.username, password=password)

#         if user:
#             login(request, user)

#             # SAFE PROFILE CHECK
#             profile, created = Profile.objects.get_or_create(user=user)

#             if profile.test_score == 0:
#                 return redirect('aptitude_test')
#             else:
#                 return redirect('home')

#         else:
#             messages.error(request, "Invalid password.")
#             return redirect('login')

#     return render(request, 'login.html')


from .models import Profile

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email').strip()
        password = request.POST.get('password')

        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, "Email not found.")
            return redirect('login')

        user = authenticate(username=user_obj.username, password=password)

        if user:
            login(request, user)

            profile, created = Profile.objects.get_or_create(user=user)
            skill_profile = SkillProfile.objects.get(user=user)

            # If no test taken
            if profile.test_score == 0:

                # ✅ If Python teacher → Python test
                if skill_profile.teach_skills.lower() == "python":
                    return redirect("aptitude_test")

                # ✅ If Flutter teacher → Flutter test
                elif skill_profile.teach_skills.lower() == "flutter":
                    return redirect("flutter_test")
                
                elif skill_profile.teach_skills.lower() == "data science":
                     return redirect("datascience_test")

            return redirect('home')

        else:
            messages.error(request, "Invalid password.")
            return redirect('login')

    return render(request, 'login.html')





from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import Profile

@login_required
@login_required
def aptitude_test(request):

    profile = Profile.objects.get(user=request.user)

    # ✅ Prevent second attempt (Professional way)
    if profile.has_taken_test:
        messages.warning(request, "You have already taken the test!")
        return redirect("my_profile")

    if request.method == "POST":

        score = 0
        answers = {
            "q1": "[1, 2, 3, 1, 2, 3]",
            "q2": "def",
            "q3": "yth",
            "q4": "3",
            "q5": "list",
            "q6": "[1, 2, 3, 4]",
            "q7": "8",
            "q8": "{}",
            "q9": "5",
            "q10": "0 1 2 Done",
        }

        for key, value in answers.items():
            if request.POST.get(key) == value:
                score += 1

        # Calculate level
        if score <= 4:
            level = "Beginner"
        elif score <= 7:
            level = "Average"
        else:
            level = "Pro"

        # ✅ Save results
        profile.test_score = score
        profile.level = level
        profile.has_taken_test = True   # VERY IMPORTANT
        profile.save()

        return redirect("my_profile")

    return render(request, "aptitude_test.html")




from .models import SkillProfile, TestScore
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

@login_required
def flutter_test(request):

    profile = SkillProfile.objects.get(user=request.user)

    # Only allow Flutter teachers
    if profile.teach_skills.lower() != "flutter":
        return redirect("profile")

    if request.method == "POST":
        score = 0

        if request.POST.get("q1") == "a":
            score += 1
        if request.POST.get("q2") == "b":
            score += 1
        if request.POST.get("q3") == "c":
            score += 1

        # Save score (only one record per user for Flutter)
        TestScore.objects.update_or_create(
            user=request.user,
            skill_name="Flutter",
            defaults={"score": score}
        )

        return redirect("my_profile")

    return render(request, "flutter_test.html")


@login_required
def datascience_test(request):

    profile = SkillProfile.objects.get(user=request.user)

    # Only Data Science users allowed
    if profile.teach_skills.lower() != "data science":
        return redirect("profile")

    # Prevent second attempt
    existing_score = TestScore.objects.filter(
        user=request.user,
        skill_name="Data Science"
    ).first()

    if existing_score:
        messages.warning(request, "You already attended the test!")
        return redirect("my_profile")

    if request.method == "POST":

        score = 0

        if request.POST.get("q1") == "b":
            score += 1

        if request.POST.get("q2") == "a":
            score += 1

        if request.POST.get("q3") == "c":
            score += 1

        if request.POST.get("q4") == "a":
            score += 1

        if request.POST.get("q5") == "b":
            score += 1

        # Save score
        TestScore.objects.create(
            user=request.user,
            skill_name="Data Science",
            score=score
        )

        return redirect("my_profile")

    return render(request, "datascience_test.html")











@login_required
def home_view(request):
    user = request.user
    try:
        user_profile = SkillProfile.objects.get(user=user)
    except SkillProfile.DoesNotExist:
        user_profile = None

    return render(request, 'home.html', {'user_profile': user_profile})


@login_required
def find_matches(request):

    user = request.user
    try:
        user_profile = SkillProfile.objects.get(user=user)
    except SkillProfile.DoesNotExist:
        messages.warning(request, "Please set your teach/learn skills in your profile.")
        return render(request, 'matches.html', {'matches': [], 'user_profile': None})

    matches = SkillProfile.objects.filter(
        teach_skills__iexact=user_profile.learn_skills,
        learn_skills__iexact=user_profile.teach_skills
    ).exclude(user=user)

    return render(request, 'matches.html', {
        'matches': matches,
        'user_profile': user_profile
    })


@login_required
def send_request(request, receiver_id):
    
    if request.method != 'POST':
        return HttpResponseBadRequest("POST required")

    receiver = get_object_or_404(User, id=receiver_id)
    if receiver == request.user:
        return JsonResponse({'status': 'error', 'message': "Can't send request to yourself."}, status=400)

    existing = ExchangeRequest.objects.filter(sender=request.user, receiver=receiver, status='pending').first()
    if existing:
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'status': 'exists', 'message': 'Request already pending.'})
        messages.info(request, "Request already pending.")
        return redirect('find_matches')

    req = ExchangeRequest.objects.create(sender=request.user, receiver=receiver)
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok', 'message': f'Connection request sent to {receiver.username}.'})
    messages.success(request, f"Connection request sent to {receiver.username}.")
    return redirect('find_matches')


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import ExchangeRequest

@login_required
def requests_page(request):
    
    user_requests = ExchangeRequest.objects.filter(receiver=request.user).order_by('-created_at')
    return render(request, 'requests.html', {'requests': user_requests})



@login_required
def accept_request(request, request_id):
    req = get_object_or_404(ExchangeRequest, id=request_id, receiver=request.user)
    req.status = 'accepted'
    req.save()
    return redirect('requests_page')

@login_required
def reject_request(request, request_id):
    req = get_object_or_404(ExchangeRequest, id=request_id, receiver=request.user)
    req.status = 'rejected'
    req.save()
    return redirect('requests_page')



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Chat


@login_required
def chat_page(request, username):
    receiver = get_object_or_404(User, username=username)

    chats = Chat.objects.filter(
        Q(sender=request.user, receiver=receiver) |
        Q(sender=receiver, receiver=request.user)
    ).order_by('timestamp')

    if request.method == "POST":
        message = request.POST.get("message")

        if message:
            Chat.objects.create(
                sender=request.user,
                receiver=receiver,
                message=message
            )

        return redirect('chat_page', username=receiver.username)

    users = User.objects.exclude(id=request.user.id)

    context = {
        'receiver': receiver,
        'chats': chats,
        'users': users,
    }

    return render(request, 'chat.html', context)
    
    
# from django.db.models import Q

# @login_required
# def chat_view(request, user_id=None):

#     # ✅ Get all accepted connections
#     connections = ExchangeRequest.objects.filter(
#         (Q(sender=request.user) | Q(receiver=request.user)),
#         status='accepted'
#     )

#     users = []
#     for conn in connections:
#         if conn.sender == request.user:
#             users.append(conn.receiver)
#         else:
#             users.append(conn.sender)

#     selected_user = None
#     messages = []

#     # ✅ If user clicked someone
#     if user_id:
#         selected_user = get_object_or_404(User, id=user_id)

#         # Send message
#         if request.method == "POST":
#             message_text = request.POST.get("message")
#             if message_text.strip():
#                 Chat.objects.create(
#                     sender=request.user,
#                     receiver=selected_user,
#                     message=message_text.strip()
#                 )
#             return redirect("chat_with_user", user_id=user_id)

#         # Load messages
#         messages = Chat.objects.filter(
#             sender__in=[request.user, selected_user],
#             receiver__in=[request.user, selected_user]
#         ).order_by("timestamp")

#     return render(request, "chat.html", {
#         "users": users,
#         "selected_user": selected_user,
#         "messages": messages,
#     })    
    
 
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import SkillProfile, ExchangeRequest

from django.contrib.auth.models import User
from django.db.models import Avg, Q

def _has_accepted_connection(user_a, user_b):
    """Return True if there's an accepted ExchangeRequest between user_a and user_b."""
    return ExchangeRequest.objects.filter(
        (Q(sender=user_a) & Q(receiver=user_b) | Q(sender=user_b) & Q(receiver=user_a)),
        status='accepted'
    ).exists()





from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.db.models import Avg, Q
from django.contrib.auth.models import User

from .models import SkillProfile, ExchangeRequest, Review
from .forms import EditProfileForm, ReviewForm
from .models import TestScore

# @login_required
# def profile_view(request, user_id):
    
#     profile_user = get_object_or_404(User, id=user_id)
   
#     skill_profile, _ = SkillProfile.objects.get_or_create(user=profile_user)

   
#     reviews = Review.objects.filter(reviewed=profile_user).select_related('reviewer')
#     avg_rating = reviews.aggregate(avg=Avg('rating'))['avg'] or 0

    
#     can_review = False
#     if request.user != profile_user:
       
#         accepted = ExchangeRequest.objects.filter(
#             (Q(sender=request.user) & Q(receiver=profile_user)) |
#             (Q(sender=profile_user) & Q(receiver=request.user)),
#             status='accepted'
#         ).exists()
#         can_review = accepted

#     context = {
#         'profile_user': profile_user,
#         'user_profile': skill_profile,
#         'reviews': reviews,
#         'avg_rating': round(avg_rating, 2) if avg_rating else 0,
#         'can_review': can_review,
#     }
#     return render(request, 'profile.html', context)







@login_required
def profile_view(request, user_id):

    profile_user = get_object_or_404(User, id=user_id)

    skill_profile, _ = SkillProfile.objects.get_or_create(user=profile_user)

    # ✅ Get Python Test Profile
    try:
        python_profile = Profile.objects.get(user=profile_user)
    except Profile.DoesNotExist:
        python_profile = None

    # ✅ Get Flutter Test Score
    flutter_score = TestScore.objects.filter(
        user=profile_user,
        skill_name="Flutter"
    ).first()
    
    datascience_score = TestScore.objects.filter(
    user=profile_user,
    skill_name="Data Science"
    ).first()

    reviews = Review.objects.filter(reviewed=profile_user)
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg'] or 0

    context = {
        'profile_user': profile_user,
        'skill_profile': skill_profile,
        'python_profile': python_profile,   # ✅ Added
        'flutter_score': flutter_score,     # ✅ Added
        'datascience_score': datascience_score,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 2),
    }

    return render(request, 'profile.html', context)





# @login_required
# def profile_view(request, user_id):
    
#     profile_user = get_object_or_404(User, id=user_id)
   
#     skill_profile, _ = SkillProfile.objects.get_or_create(user=profile_user)

#     reviews = Review.objects.filter(reviewed=profile_user).select_related('reviewer')
#     avg_rating = reviews.aggregate(avg=Avg('rating'))['avg'] or 0

#     can_review = False
#     if request.user != profile_user:
#         accepted = ExchangeRequest.objects.filter(
#             (Q(sender=request.user) & Q(receiver=profile_user)) |
#             (Q(sender=profile_user) & Q(receiver=request.user)),
#             status='accepted'
#         ).exists()
#         can_review = accepted

#     # ✅ Get Flutter Test Score (for profile user)
#     flutter_score = TestScore.objects.filter(
#         user=profile_user,
#         skill_name="Flutter"
#     ).first()

#     context = {
#         'profile_user': profile_user,
#         'skill_profile': skill_profile,
#         'reviews': reviews,
#         'avg_rating': round(avg_rating, 2) if avg_rating else 0,
#         'can_review': can_review,
#         'flutter_score': flutter_score,  # added
#     }

#     return render(request, 'profile.html', context)





@login_required
def edit_profile(request):
   
    skill_profile, _ = SkillProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = EditProfileForm(request.POST, instance=skill_profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect(reverse('profile', kwargs={'user_id': request.user.id}))
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = EditProfileForm(instance=skill_profile, user=request.user)
    return render(request, 'edit_profile.html', {'form': form})

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Review, ExchangeRequest
from django.contrib.auth.decorators import login_required


from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import render
from .models import ExchangeRequest, Review


@login_required
def review_page(request):
   
    accepted_users = set()

    accepted_sent = ExchangeRequest.objects.filter(
        sender=request.user, status='accepted'
    )
    accepted_received = ExchangeRequest.objects.filter(
        receiver=request.user, status='accepted'
    )

    for req in accepted_sent:
        accepted_users.add(req.receiver)
    for req in accepted_received:
        accepted_users.add(req.sender)

    if request.method == "POST":
        reviewed_id = request.POST.get("reviewed_id")
        rating = request.POST.get("rating")
        comment = request.POST.get("comment")

        if reviewed_id and rating and comment:
            reviewed_user = User.objects.get(id=reviewed_id)

           
            existing_review = Review.objects.filter(
                reviewer=request.user,
                reviewed=reviewed_user
            ).first()

            if existing_review:
                existing_review.rating = rating
                existing_review.comment = comment
                existing_review.save()
                messages.success(request, "✅ Review updated successfully!")
            else:
                Review.objects.create(
                    reviewer=request.user,
                    reviewed=reviewed_user,
                    rating=rating,
                    comment=comment
                )
                messages.success(request, "✅ Review submitted successfully!")
        else:
            messages.error(request, "⚠️ All fields are required!")

    return render(request, "review.html", {
        "connected_users": accepted_users,
        "stars": [1, 2, 3, 4, 5]  
    })






    
    
    
from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def logout_confirm(request):
    return render(request, "logout.html")

@login_required
def logout_user(request):
    logout(request)
    messages.success(request, "You have logged out successfully!")
    return redirect("login")  # Change to your login page name



from django.shortcuts import render
from .models import Job

def job_list(request):
    jobs = Job.objects.all().order_by('-created_at')
    return render(request, 'job_list.html', {'jobs': jobs})



from django.shortcuts import render
from .models import Skill

def skills(request):
    all_skills = Skill.objects.all()
    return render(request, 'skills.html', {'skills': all_skills})

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Skill, SkillTestQuestion, SkillTestResult
import random


def calculate_level(score):
    if score >= 8:
        return "Pro"
    elif score >= 6:
        return "Good"
    elif score >= 4:
        return "Intermediate"
    else:
        return "Beginner"
    
    
@login_required
def take_test(request, skill_id):

    skill = get_object_or_404(Skill, id=skill_id)

    # Get all questions for that skill
    questions = list(SkillTestQuestion.objects.filter(skill=skill))

    # Shuffle questions randomly
    random.shuffle(questions)

    # Take only 10 questions
    questions = questions[:10]

    if request.method == "POST":
        score = 0

        for question in questions:
            selected_answer = request.POST.get(str(question.id))

            if selected_answer == question.correct_answer:
                score += 1

        # Calculate level
        level = calculate_level(score)

        # Save result
        SkillTestResult.objects.create(
            user=request.user,
            skill=skill,
            score=score,
            level=level
        )

        return render(request, "test_result.html", {
            "score": score,
            "level": level,
            "skill": skill
        })

    return render(request, "take_test.html", {
        "skill": skill,
        "questions": questions
    })
    
    
    
    
# @login_required
# def profile(request):
#     results = SkillTestResult.objects.filter(user=request.user)

#     return render(request, "profile.html", {
#         "results": results
#     })
    
    
    
@login_required
def profile(request):

    skill_profile = SkillProfile.objects.get(user=request.user)

    # Python Score
    try:
        python_profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        python_profile = None

    # Flutter Score
    flutter_score = TestScore.objects.filter(
        user=request.user,
        skill_name="Flutter"
    ).first()

    # Data Science Score
    datascience_score = TestScore.objects.filter(
        user=request.user,
        skill_name="Data Science"
    ).first()

    reviews = Review.objects.filter(reviewed=request.user)

    return render(request, "profile.html", {
        "skill_profile": skill_profile,
        "profile_user": request.user,
        "python_profile": python_profile,
        "flutter_score": flutter_score,
        "datascience_score": datascience_score,
        "reviews": reviews
    })
    
    
    
# @login_required
# def generate_certificate(request):

#     certificate = Certificate.objects.filter(
#         user=request.user,
#         completed=True
#     ).first()

#     if not certificate:
#         return HttpResponse("Certificate not available")

#     response = HttpResponse(content_type='application/pdf')
#     response['Content-Disposition'] = 'attachment; filename="certificate.pdf"'

#     p = canvas.Canvas(response)

#     p.setFont("Helvetica-Bold", 26)
#     p.drawString(150, 750, "Certificate of Completion")

#     p.setFont("Helvetica", 18)
#     p.drawString(100, 680, "This certifies that")

#     p.setFont("Helvetica-Bold", 22)
#     p.drawString(180, 640, request.user.username)

#     p.setFont("Helvetica", 18)
#     p.drawString(100, 590, "has successfully completed")

#     p.setFont("Helvetica-Bold", 20)
#     p.drawString(180, 550, certificate.skill_name)

#     p.setFont("Helvetica", 16)
#     p.drawString(100, 500, f"Score: {certificate.score}")

#     p.drawString(100, 450, "Skill Bridge Platform")

#     p.save()

#     return response    
    


@login_required
def assessment_view(request):

    profile = SkillProfile.objects.get(user=request.user)
    
    if not profile.course_completed:
      return HttpResponse("Complete the course first")

    skill = profile.learn_skills.strip().lower()

    questions = []

    # PYTHON QUESTIONS
    if skill == "python":
        questions = [
            {
                "question": "Which keyword is used to define a function?",
                "options": ["func", "define", "def", "function"],
                "answer": "def"
            },
            {
                "question": "Which data type is mutable?",
                "options": ["tuple", "list", "string", "int"],
                "answer": "list"
            },
            {
                "question": "Which loop is used to iterate?",
                "options": ["for", "repeat", "iterate", "loop"],
                "answer": "for"
            },
            {
            "question": "Which library is used for machine learning?",
            "options": ["Scikit-learn", "Bootstrap", "React", "Flutter"],
            "answer": "Scikit-learn"
        },
        {
            "question": "Which graph shows trends over time?",
            "options": ["Line Chart", "Pie Chart", "Table", "Stack"],
            "answer": "Line Chart"
        },
        {
            "question": "Which Python library is used for deep learning?",
            "options": ["TensorFlow", "Pillow", "Tkinter", "BeautifulSoup"],
            "answer": "TensorFlow"
        }
        ]

    # FLUTTER QUESTIONS
    elif skill == "flutter":
        questions = [
            {
                "question": "Flutter is developed by?",
                "options": ["Apple", "Google", "Microsoft", "Meta"],
                "answer": "Google"
            },
            {
                "question": "Which language Flutter uses?",
                "options": ["Python", "Dart", "Java", "C++"],
                "answer": "Dart"
            },
            {
                "question": "Which widget is used for layout?",
                "options": ["Column", "Data", "Loop", "Class"],
                "answer": "Column"
            },
        ]

    # DATA SCIENCE QUESTIONS
    elif "data" in skill:
        questions = [
            {
                "question": "Which library is used for data analysis?",
                "options": ["NumPy", "Pandas", "HTML", "CSS"],
                "answer": "Pandas"
            },
            {
                "question": "Which language is popular in Data Science?",
                "options": ["Python", "PHP", "C", "HTML"],
                "answer": "Python"
            },
            {
                "question": "Which chart shows data visually?",
                "options": ["Graph", "Loop", "String", "Tuple"],
                "answer": "Graph"
            },
            
        ]

    # SUBMIT TEST
    if request.method == "POST":

        score = 0

        for i, q in enumerate(questions):
            user_answer = request.POST.get(f"q{i}")

            if user_answer == q["answer"]:
                score += 1

        passed = score >= 2

        AssessmentResult.objects.update_or_create(
            user=request.user,
            skill=profile.learn_skills,
            defaults={
                "score": score,
                "passed": passed
            }
        )

        return render(request, "assessment_result.html", {
            "score": score,
            "passed": passed
        })

    return render(request, "assessment.html", {
        "questions": questions,
        "skill": profile.learn_skills
    })
    
    
    
    
    
    
@login_required
def certificate_view(request):

    profile = SkillProfile.objects.get(user=request.user)

    result = AssessmentResult.objects.filter(
        user=request.user,
        skill=profile.learn_skills,
        passed=True
    ).first()

    if not result:
        return HttpResponse("Pass the assessment first")

    return render(request, "certificate.html", {
        "user": request.user,
        "skill": profile.learn_skills
    })





@login_required
def complete_course(request, user_id):

    student = User.objects.get(id=user_id)

    profile = SkillProfile.objects.get(user=student)

    profile.course_completed = True
    profile.save()

    messages.success(request, "Course marked as completed!")

    return redirect("profile", user_id=user_id)

