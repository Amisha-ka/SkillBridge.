from django.db import models
from django.contrib.auth.models import User


# 1️⃣ Skill model FIRST
class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    
    def __str__(self):
        return self.name


class SkillProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    teach_skills = models.CharField(max_length=100, default="Not Specified")
    learn_skills = models.CharField(max_length=100, default="Not Specified")
    course_completed = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username




class ExchangeRequest(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_requests')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_requests')
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username} → {self.receiver.username} ({self.status})"
  
  
  
from django.db import models
from django.contrib.auth.models import User

class Chat(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_messages")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_messages")
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} to {self.receiver}: {self.message[:20]}"
    
    

class Review(models.Model):
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews')
    reviewed = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_reviews')
    rating = models.PositiveSmallIntegerField()  # 1-5
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review: {self.reviewer.username} → {self.reviewed.username} ({self.rating})"
    
    
    
    
    
from django.db import models

class Job(models.Model):
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    skills = models.CharField(max_length=300)
    description = models.TextField()
    apply_link = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
    
    

    
class SkillTestQuestion(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    question = models.TextField()
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.skill.name} - {self.question[:30]}"
    
    
class SkillTestResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    score = models.IntegerField()
    level = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.user.username} - {self.skill.name} ({self.level})"    
    
    
from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    test_score = models.IntegerField(default=0)
    level = models.CharField(max_length=20, default="Beginner")
    has_taken_test = models.BooleanField(default=False)
    
    
    
    
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)    
        
        
from django.db import models
from django.contrib.auth.models import User

class TestScore(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    skill_name = models.CharField(max_length=100)
    score = models.IntegerField()

    def __str__(self):
        return f"{self.user.username} - {self.skill_name} - {self.score}"   
    
    
# from django.db import models
# from django.contrib.auth.models import User

# class Certificate(models.Model):
#     user = models.ForeignKey(User, on_delete=models.CASCADE)
#     skill_name = models.CharField(max_length=100)
#     score = models.IntegerField()
#     completed = models.BooleanField(default=False)
#     date = models.DateField(auto_now_add=True)

#     def __str__(self):
#         return self.user.username         
    
    
    
from django.db import models
from django.contrib.auth.models import User

class AssessmentResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    skill = models.CharField(max_length=100)
    score = models.IntegerField()
    passed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.skill}"    
    
    
class CourseCompletion(models.Model):

    learner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="learner_courses"
    )

    mentor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="mentor_courses"
    )

    skill = models.CharField(max_length=100)

    unlocked = models.BooleanField(default=False)

    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.learner.username} - {self.skill}"    



