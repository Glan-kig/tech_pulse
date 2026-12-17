import logging
from html import escape

from django.core.mail import EmailMultiAlternatives, send_mail
from django.conf import settings
from .models import Comment, Contact

logger = logging.getLogger(__name__)


def send_contact_email_task(contact_id):
    """Tâche exécutée en arrière-plan par le worker Django-Q"""
    try:
        contact = Contact.objects.get(id=contact_id)
        subject = f"[TechPulse Contact] {contact.subject}"
        message_body = f"Message de : {contact.name} ({contact.email})\n\n{contact.message}"

        send_mail(
            subject=subject,
            message=message_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_EMAIL_RECIPIENT],
            fail_silently=False,
        )
        print(f"[ASYNC TASK SUCCESS] E-mail envoyé pour le contact ID: {contact_id}")
    except Contact.DoesNotExist:
        logger.warning("Contact ID %s introuvable lors de l'envoi de l'e-mail.", contact_id)
    except Exception:
        logger.exception("Erreur SMTP lors de l'envoi de l'e-mail pour le contact ID %s.", contact_id)


def send_comment_reply_email_task(comment_id):
    """Notifie l'auteur d'un commentaire lorsqu'il reçoit une réponse."""
    try:
        reply = Comment.objects.select_related(
            'article', 'author', 'parent__author'
        ).get(pk=comment_id)
        if not reply.parent_id:
            return

        recipient = reply.parent.author
        if not recipient.email or recipient.pk == reply.author_id:
            return

        send_mail(
            subject=f"Nouvelle réponse à votre commentaire sur {reply.article.title}",
            message=(
                f"Bonjour {recipient.username},\n\n"
                f"{reply.author.username} a répondu à votre commentaire sur "
                f'"{reply.article.title}" :\n\n{reply.content}\n\n'
                "Consultez l'article pour voir la discussion."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient.email],
            fail_silently=False,
        )
    except Comment.DoesNotExist:
        logger.warning(
            "Commentaire réponse ID %s introuvable lors de l'envoi de l'e-mail.",
            comment_id,
        )
    except Exception:
        logger.exception(
            "Erreur SMTP lors de l'envoi de l'e-mail pour la réponse ID %s.",
            comment_id,
        )


def send_welcome_email_task(user_id):
    """Tâche d'envoi du mail de bienvenue"""
    from django.contrib.auth.models import User
    try:
        user = User.objects.get(id=user_id)
        if user.email:
            subject = "Bienvenue sur TechPulse !"
            username = escape(str(user.username))
            message = (
                f"Bonjour {user.username},\n\n"
                "Bienvenue sur TechPulse ! Votre compte est maintenant actif.\n"
                "Vous pouvez retrouver le flux, vos articles favoris et la communauté depuis le lien suivant :\n"
            )

            raw_host_url = getattr(
                settings,
                'HOST_FRONT',
                'https://tech-pulse-front.glenkig40.workers.dev',
            ).rstrip('/')
            message = f"{message}{raw_host_url}\n"
            host_url = escape(str(raw_host_url), quote=True)
                    
            html_message = f"""
                    <div style="background-color: #0b0e14; padding: 35px 20px; min-height: 100%; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
                        <table align="center" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 550px; background-color: #11151c; border: 1px solid #222936; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.25);">
                            <tr>
                                <td style="padding: 35px 35px 20px 35px; border-bottom: 1px solid #1f2633;">
                                    <span style="font-family: 'Courier New', Courier, monospace; color: #0ea5e9; font-weight: bold; font-size: 14px; letter-spacing: 1px; display: block; margin-bottom: 5px;">
                                        &gt; CONNEXION INITIALISÉE_
                                    </span>
                                    <h1 style="color: #ffffff; font-size: 24px; font-weight: 700; margin: 0; letter-spacing: -0.5px;">TechPulse Terminal</h1>
                                </td>
                            </tr>
                            <tr>
                                <td style="padding: 30px 35px 25px 35px;">
                                    <p style="color: #ffffff; font-size: 16px; font-weight: 600; margin-top: 0; margin-bottom: 16px;">
                                                Bonjour <span style="color: #38bdf8;">{username}</span>,</p>
                                    <p style="color: #94a3b8; font-size: 14px; line-height: 1.6; margin-bottom: 16px;">
                                        Toute l'équipe est ravie de vous compter parmi les membres du réseau <strong style="color: #e2e8f0;">TechPulse</strong>. Votre session a été synchronisée et sécurisée avec succès.
                                    </p>
                                    <p style="color: #94a3b8; font-size: 14px; line-height: 1.6; margin-bottom: 30px;">
                                        Vous disposez maintenant d'un accès complet pour analyser le flux technologique, sauvegarder vos articles favoris et échanger avec la communauté de développeurs.
                                    </p>
                                    <table border="0" cellpadding="0" cellspacing="0" width="100%">
                                        <tr>
                                            <td align="center">
                                                <table border="0" cellpadding="0" cellspacing="0" style="border-collapse: separate;">
                                                    <tr>
                                                        <td align="center" bgcolor="#0ea5e9" style="border-radius: 6px;">
                                                            <a href="{host_url}" target="_blank" style="display: inline-block; font-size: 13px; font-weight: 700; color: #0b0e14; text-decoration: none; padding: 14px 28px; text-transform: uppercase; letter-spacing: 0.5px; border-radius: 6px; background-color: #0ea5e9;">
                                                                Accéder au Flux Principal
                                                            </a>
                                                        </td>
                                                    </tr>
                                                </table>
                                            </td>
                                        </tr>
                                    </table>
                                </td>
                            </tr>
                            <tr>
                                <td style="padding: 20px 35px 25px 35px; border-top: 1px solid #1f2633; background-color: #0e1219; text-align: center;">
                                    <p style="font-size: 11px; font-family: 'Courier New', Courier, monospace; color: #475569; margin: 0; text-transform: uppercase; letter-spacing: 0.5px;">
                                        TechPulse Terminal v1.0 — Génération Automatique
                                    </p>
                                </td>
                            </tr>
                        </table>
                    </div>
                    """
                    
            email = EmailMultiAlternatives(
                subject=subject,
                body=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email],
            )
            email.reply_to = [settings.EMAIL_FROM_ADDRESS] if getattr(settings, 'EMAIL_FROM_ADDRESS', None) else None
            email.extra_headers = {
                'X-Auto-Response-Suppress': 'All',
                'Auto-Submitted': 'auto-generated',
            }
            email.attach_alternative(html_message, 'text/html')
            email.send(fail_silently=False)

            print(f"[ASYNC TASK SUCCESS] Mail de bienvenue envoyé à {user.email}")
    except Exception:
        logger.exception("Erreur lors de l'envoi de l'e-mail de bienvenue pour l'utilisateur ID %s.", user_id)
