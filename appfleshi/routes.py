from flask import render_template, url_for, redirect, flash, request
from flask_login import login_required, login_user, logout_user, current_user
from appfleshi.forms import LoginForm, RegisterForm, PhotoForm, UpdateProfileForm
from appfleshi import app, database, bcrypt
from appfleshi.models import User, Photo
import os
from werkzeug.utils import secure_filename
import time


@app.route('/', methods=['GET', 'POST'])
def homepage():
    login_form = LoginForm()
    if login_form.validate_on_submit():
        user = User.query.filter_by(email=login_form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, login_form.password.data):
            login_user(user)
            return redirect(url_for('profile', user_id=user.id))
    return render_template('homepage.html', form=login_form)


@app.route('/profile/<user_id>', methods=['GET', 'POST'])
@login_required
def profile(user_id):
    if int(user_id) == int(current_user.id):
        user_data = current_user
        photo_form = PhotoForm()
        if photo_form.validate_on_submit():
            file = photo_form.photo.data
            filename, ext = os.path.splitext(file.filename)
            unique_name = f"{filename}_{int(time.time())}{ext}"
            if not os.path.exists(app.config['UPLOAD_FOLDER']):
                os.makedirs(app.config['UPLOAD_FOLDER'])
            # ---------------------------

            pic_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
            file.save(pic_path)
            photo = Photo(file_name=unique_name, user_id=current_user.id)
            database.session.add(photo)
            flash('Nova foto adicionada ao seu perfil!', 'success')
            database.session.commit()

            return redirect(url_for('profile', user_id=current_user.id))

        return render_template('profile.html', user=user_data, form=photo_form)
    else:
        user = User.query.get(int(user_id))
        if user:
            return render_template('profile.html', user=user, form=None)
        else:
            flash('Usuário não encontrado.', 'error')
            return redirect(url_for('feed'))


@app.route('/createaccount', methods=['GET', 'POST'])
def createaccount():
    register_form = RegisterForm()
    if register_form.validate_on_submit():
        password = bcrypt.generate_password_hash(register_form.password.data)
        profile_filename = 'default.jpg'

        PROFILE_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static/profile_pics')
        if register_form.profile_pic.data:
            original_filename = secure_filename(register_form.profile_pic.data.filename)

            if not os.path.exists(PROFILE_FOLDER):
                os.makedirs(PROFILE_FOLDER)

            pic_path = os.path.join(PROFILE_FOLDER, original_filename)
            register_form.profile_pic.data.save(pic_path)
            profile_filename = original_filename

        user = User(
            username=register_form.username.data,
            password=password,
            email=register_form.email.data,
            profile_pic=profile_filename,
            bio=''
        )

        database.session.add(user)
        database.session.commit()
        login_user(user, remember=True)

        return redirect(url_for('profile', user_id=user.id))
    return render_template('createaccount.html', form=register_form)


@app.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('homepage'))


@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    form = UpdateProfileForm()

    if form.validate_on_submit():
        if form.profile_pic.data:
            filename = secure_filename(form.profile_pic.data.filename)
            PROFILE_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static/profile_pics')

            if not os.path.exists(PROFILE_FOLDER):
                os.makedirs(PROFILE_FOLDER)

            pic_path = os.path.join(PROFILE_FOLDER, filename)
            form.profile_pic.data.save(pic_path)
            current_user.profile_pic = filename

        current_user.username = form.username.data
        current_user.email = form.email.data
        current_user.bio = form.bio.data

        database.session.commit()
        flash('Seu perfil foi atualizado com sucesso!', 'success')
        return redirect(url_for('profile', user_id=current_user.id))

    elif request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
        form.bio.data = current_user.bio

    return render_template('edit_profile.html', title='Editar Perfil', form=form)


@app.route("/feed")
@login_required
def feed():
    photos = Photo.query.order_by(Photo.id.desc()).all()
    return render_template("feed.html", photos=photos)


@app.route("/share_to_profile/<int:photo_id>", methods=['POST'])
@login_required
def share_to_profile(photo_id):
    original_photo = Photo.query.get(photo_id)
    if not original_photo:
        flash('A foto não foi encontrada.', 'error')
        return redirect(url_for('feed'))

    existing_share = Photo.query.filter_by(
        file_name=original_photo.file_name,
        user_id=current_user.id
    ).first()

    if existing_share:
        flash('Esta foto já está no seu perfil!', 'info')
        return redirect(url_for('profile', user_id=current_user.id))

    shared_photo = Photo(
        file_name=original_photo.file_name,
        user_id=current_user.id
    )
    database.session.add(shared_photo)
    database.session.commit()
    flash('Foto compartilhada com sucesso no seu perfil!', 'success')
    return redirect(url_for('profile', user_id=current_user.id))


@app.route("/delete_photo/<int:photo_id>", methods=['POST'])
@login_required
def delete_photo(photo_id):
    photo_to_delete = Photo.query.get(photo_id)

    if photo_to_delete and photo_to_delete.user_id == current_user.id:
        try:
            database.session.delete(photo_to_delete)
            database.session.commit()
            flash('Foto removida com sucesso do seu perfil!', 'success')

        except Exception as e:
            database.session.rollback()
            flash(f'Ocorreu um erro ao tentar excluir a foto: {e}', 'error')
    else:
        flash('Você não tem permissão para excluir esta foto ou ela não existe.', 'error')
    return redirect(url_for('profile', user_id=current_user.id))
