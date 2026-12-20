from urllib.parse import urlencode
import resend
from app.api.config.config import settings

class EmailService:
    """Service responsible for sending emails."""

    def __init__(self):
        resend.api_key = settings.RESEND_API_KEY

    def send_password_reset_email(self, email: str, token: str) -> None:
        """Send a password reset email to the user."""

        query = urlencode({"token": token})
        reset_url = f"{settings.FRONTEND_URL}/reset-password?{query}"

        params: resend.Emails.SendParams = {
            "from": settings.EMAIL_FROM,
            "to": [email],
            "subject": "Recuperación de contraseña | AIEducational",
            "html": f"""
                <!DOCTYPE html>
                <html lang="es">
                <head>
                    <meta charset="UTF-8">
                    <meta name="viewport" content="width=device-width, initial-scale=1.0">
                    <title>Recuperación de contraseña</title>
                </head>
                <body style="
                    margin: 0;
                    padding: 30px 15px;
                    background-color: #f1f5f9;
                    font-family: Arial, Helvetica, sans-serif;
                    color: #334155;
                ">
                    <div style="
                        max-width: 560px;
                        margin: 0 auto;
                        background-color: #ffffff;
                        border-radius: 12px;
                        overflow: hidden;
                    ">

                        <div style="
                            background-color: #009688;
                            padding: 30px 20px;
                            text-align: center;
                        ">
                            <h1 style="
                                margin: 0;
                                color: #ffffff;
                                font-size: 28px;
                            ">
                                AIEducational
                            </h1>

                            <p style="
                                margin: 8px 0 0;
                                color: #e0f2f1;
                                font-size: 12px;
                                letter-spacing: 2px;
                            ">
                                PLATAFORMA EDUCATIVA
                            </p>
                        </div>

                        <div style="padding: 35px 30px;">

                            <h2 style="
                                margin-top: 0;
                                color: #009688;
                                text-align: center;
                                font-size: 23px;
                            ">
                                ¿Olvidaste tu contraseña?
                            </h2>

                            <p>¡Hola!</p>

                            <p style="line-height: 1.7;">
                                Hemos recibido una solicitud para restablecer
                                la contraseña de tu cuenta de AIEducational.
                            </p>

                            <p style="line-height: 1.7;">
                                Para crear una nueva contraseña, haz clic
                                en el siguiente botón:
                            </p>

                            <div style="
                                text-align: center;
                                margin: 30px 0;
                            ">
                                <a href="{reset_url}" style="
                                    display: inline-block;
                                    padding: 14px 28px;
                                    background-color: #009688;
                                    color: #ffffff;
                                    text-decoration: none;
                                    font-weight: bold;
                                    border-radius: 7px;
                                ">
                                    Restablecer contraseña
                                </a>
                            </div>

                            <p style="
                                color: #64748b;
                                font-size: 13px;
                                line-height: 1.7;
                            ">
                                Este enlace es válido durante 30 minutos.
                                Si no solicitaste este cambio, puedes ignorar
                                este correo. Tu contraseña actual seguirá
                                siendo la misma.
                            </p>

                            <hr style="
                                border: none;
                                border-top: 1px solid #e2e8f0;
                                margin: 30px 0 20px;
                            ">

                            <p style="
                                margin: 0;
                                color: #94a3b8;
                                font-size: 12px;
                                text-align: center;
                            ">
                                © 2026 AIEducational. Todos los derechos reservados.
                            </p>

                        </div>
                    </div>
                </body>
                </html>
            """,
            "text": f"""
AIEducational - Recuperación de contraseña

¡Hola!

Hemos recibido una solicitud para restablecer la contraseña
de tu cuenta de AIEducational.

Para crear una nueva contraseña, visita el siguiente enlace:

{reset_url}

Este enlace es válido durante 30 minutos.

Si no solicitaste este cambio, puedes ignorar este correo.
Tu contraseña actual seguirá siendo la misma.

© 2026 AIEducational.
            """
        }

        resend.Emails.send(params)