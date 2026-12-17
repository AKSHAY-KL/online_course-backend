from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser): # here why i used this beacuse i need properties from the user model
    class Role(models.TextChoices):

        Learner='learner'
        Instructor='instructor'
        Admin='admin'
    # choice=[('learner','Learner'),('instructor','Instructor'),('Admin','admin')]
    # role=models.CharField(max_length=20,choices=choice,default='learner')
    role=models.CharField(max_length=20,choices=Role,default=Role.Learner)

