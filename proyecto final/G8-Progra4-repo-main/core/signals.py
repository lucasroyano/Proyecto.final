from allauth.account.signals import user_signed_up
from django.dispatch import receiver
from django.core.mail import send_mail

@receiver(user_signed_up)
def send_welcome_email(request, user, **kwargs):
    send_mail(
        'Bienvenido a Taekwondo Team',
        f'Hola {user.username}, gracias por registrarte en Taekwondo Team. ¡Esperamos que disfrutes de nuestros productos!',
        'noreply@taekwondoteam.com',
        [user.email],
        fail_silently=False,
    )
