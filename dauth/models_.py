from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from dloja.models import Loja

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    empresas = models.ManyToManyField(Loja, blank=True, related_name='usuarios')

    failed_login_attempts = models.IntegerField(default=0) # Campo personalizado

    def __str__(self):
        return self.user.username
      
    

@receiver(post_save, sender = User)
def create_profile(sender, instance, created, **kwargs):
	if created:
		UserProfile.objects.create(user = instance)

@receiver(post_save, sender=User)
def save_profile(sender, instance, **kwargs):
	instance.profile.save()


