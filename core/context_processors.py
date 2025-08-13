from .models import ParqueaderoPrivado

def parqueadero_context(request):
    parqueadero = None
    es_parqueadero = False
    if request.user.is_authenticated:
        es_parqueadero = request.session.get('es_parqueadero', False)
        if es_parqueadero:
            parqueadero = ParqueaderoPrivado.objects.filter(user=request.user).first()
    return {'parqueadero': parqueadero, 'es_parqueadero': es_parqueadero}
