from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render
from .forms import RegisterForm, LoginForm, ParqueaderoPrivadoForm, ReservaForm, OpinionForm
from .models import ParqueaderoPrivado, Reserva, Opinion
from django.contrib.auth.models import User

# Create your views here.
def landing_page(request):
    return render(request, 'core/landing_page.html')

def register(request):
    if request.method == 'POST':
        if 'nombre_parqueadero' in request.POST:
            parqueadero_form = ParqueaderoPrivadoForm(request.POST)
            if parqueadero_form.is_valid():
                parqueadero_form.save()
                return redirect('login')
        else:
            form = RegisterForm(request.POST)
            if form.is_valid():
                form.save()
                return redirect('login')
    else:
        form = RegisterForm()
        parqueadero_form = ParqueaderoPrivadoForm()
    return render(request, 'core/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            parqueadero = ParqueaderoPrivado.objects.filter(nit=user.username).first()
            if parqueadero:
                request.session['es_parqueadero'] = True
                return redirect('parqueadero_dashboard')
            else:
                request.session['es_parqueadero'] = False
            return redirect('mapa')
    else:
        form = LoginForm()
    return render(request, 'core/login.html', {'form': form})

@login_required
def mapa(request):
    parqueaderos = ParqueaderoPrivado.objects.all()
    return render(request, 'core/mapa.html', {'parqueaderos': parqueaderos})

@login_required
def mis_datos(request):
    return render(request, 'core/mis_datos.html')

def parqueadero_register(request):
    if request.method == 'POST':
        form = ParqueaderoPrivadoForm(request.POST, request.FILES)
        if form.is_valid():
            # Crear usuario de Django para el parqueadero
            nit = form.cleaned_data['nit']
            password = form.cleaned_data['password']
            if User.objects.filter(username=nit).exists():
                form.add_error('nit', 'Ya existe un usuario con este NIT.')
            else:
                user = User.objects.create_user(username=nit, password=password)
                parqueadero = form.save(commit=False)
                parqueadero.user = user
                parqueadero.password = password  # Opcional: puedes eliminar este campo si solo usas User
                parqueadero.save()
                return redirect('parqueadero_login')
    else:
        form = ParqueaderoPrivadoForm()
    return render(request, 'core/parqueadero_register.html', {'form': form})

def parqueadero_login(request):
    error = None
    if request.method == 'POST':
        nit = request.POST.get('nit')
        password = request.POST.get('password')
        user = authenticate(request, username=nit, password=password)
        if user is not None:
            auth_login(request, user)
            request.session['es_parqueadero'] = True
            return redirect('parqueadero_dashboard')
        else:
            error = 'NIT o contraseña incorrectos.'
    return render(request, 'core/parqueadero_login.html', {'error': error})

def parqueadero_dashboard(request):
    parqueadero = ParqueaderoPrivado.objects.filter(nit=request.user.username).first()
    cupos_disponibles = 10
    tarifa_hora = 3000
    tarifa_media_hora = 2000
    tarifa_dia = 15000
    if request.method == 'POST' and 'atender_reserva_id' in request.POST:
        reserva_id = request.POST.get('atender_reserva_id')
        reserva = Reserva.objects.filter(id=reserva_id, parqueadero=parqueadero).first()
        if reserva:
            reserva.atendido = True
            reserva.save()
    reservas_nuevas = Reserva.objects.filter(parqueadero=parqueadero, atendido=False).order_by('-fecha_reserva')
    notificaciones = reservas_nuevas.count()
    mostrar_reservas = request.GET.get('mostrar_reservas') == '1'
    if request.method == 'POST' and 'atender_reserva_id' not in request.POST:
        cupos_disponibles = request.POST.get('cupos', cupos_disponibles)
        tarifa_hora = request.POST.get('tarifa_hora', tarifa_hora)
        tarifa_media_hora = request.POST.get('tarifa_media_hora', tarifa_media_hora)
        tarifa_dia = request.POST.get('tarifa_dia', tarifa_dia)
    return render(request, 'core/parqueadero_dashboard.html', {
        'parqueadero': parqueadero,
        'cupos_disponibles': cupos_disponibles,
        'tarifa_hora': tarifa_hora,
        'tarifa_media_hora': tarifa_media_hora,
        'tarifa_dia': tarifa_dia,
        'notificaciones': notificaciones,
        'reservas_nuevas': reservas_nuevas if mostrar_reservas else None,
        # Para el navbar:
        'parqueadero': parqueadero
    })

@login_required
def reservar(request, parqueadero_id):
    parqueadero = ParqueaderoPrivado.objects.get(id=parqueadero_id)
    disponibilidad = 10  # Simulación, puedes ajustar para usar un campo real
    mensaje = None
    opiniones = parqueadero.opiniones.order_by('-fecha')[:5]
    if request.method == 'POST':
        if 'calificacion' in request.POST:
            op_form = OpinionForm(request.POST)
            if op_form.is_valid():
                nueva_opinion = op_form.save(commit=False)
                nueva_opinion.parqueadero = parqueadero
                nueva_opinion.usuario = request.user.username if request.user.is_authenticated else 'Anónimo'
                nueva_opinion.save()
                mensaje = '¡Gracias por tu opinión!'
            form = ReservaForm(initial={'parqueadero_id': parqueadero.id})
        else:
            form = ReservaForm(request.POST)
            op_form = OpinionForm()
            if form.is_valid():
                Reserva.objects.create(
                    parqueadero=parqueadero,
                    nombre_usuario=form.cleaned_data['nombre_usuario'],
                    placa=form.cleaned_data['placa'],
                    tipo_vehiculo=form.cleaned_data['tipo_vehiculo'],
                    hora_reserva=form.cleaned_data['horas']
                )
                mensaje = '¡Reserva realizada con éxito!'
    else:
        form = ReservaForm(initial={'parqueadero_id': parqueadero.id})
        op_form = OpinionForm()
    return render(request, 'core/reservar.html', {
        'parqueadero': parqueadero,
        'form': form,
        'op_form': op_form,
        'opiniones': opiniones,
        'disponibilidad': disponibilidad,
        'mensaje': mensaje
    })