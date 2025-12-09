from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FileField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length
# Importe o validador para tipos de arquivo (Flask-WTF extension)
from flask_wtf.file import FileAllowed, FileRequired
from appfleshi.models import User


class PhotoForm(FlaskForm):
    photo = FileField("Foto", validators=[DataRequired()])
    submit = SubmitField("Postar")

class LoginForm(FlaskForm):
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    password = PasswordField("Senha", validators=[DataRequired()])
    submit = SubmitField("Entrar")

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if not user:
            raise ValidationError("Usuário não encontrado!")
        return None

class RegisterForm(FlaskForm):
    email = StringField("E-mail:", validators=[DataRequired(), Email()])
    username = StringField("Nome de usuário:", validators=[DataRequired(), Length(min=2, max=20)])
    password = PasswordField("Senha:", validators=[DataRequired(), Length(min=6, max=60)])
    confirm_password = PasswordField("Confirmar senha:", validators=[DataRequired(), EqualTo("password")])
    profile_pic = FileField("Foto de Perfil (Opcional)", validators=[FileAllowed(['jpg', 'png', 'jpeg'], 'Apenas imagens JPG, PNG ou JPEG são permitidas!')])
    submit = SubmitField("Criar conta")

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("Email ja cadastrado!")
        return None

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("Usuário ja cadastrado!")
        return None


from flask_login import current_user



class UpdateProfileForm(FlaskForm):
    # Campos que o usuário pode editar
    username = StringField("Nome de usuário", validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    bio = TextAreaField("Biografia", validators=[Length(max=160)])  # Campo de texto maior

    # Foto de perfil é opcional na edição
    profile_pic = FileField("Atualizar Foto de Perfil (Opcional)", validators=[
        FileAllowed(['jpg', 'png', 'jpeg'], 'Apenas imagens JPG, PNG ou JPEG são permitidas!')])

    submit = SubmitField("Salvar Alterações")

    # Validação personalizada para checar unicidade, excluindo o próprio usuário atual
    def validate_email(self, email):
        if email.data != current_user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError("Este email já está em uso por outro usuário.")

    def validate_username(self, username):
        if username.data != current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError("Este nome de usuário já está em uso por outro usuário.")
