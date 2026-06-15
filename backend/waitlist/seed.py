import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import Role, User
from rooms.models import Building, Equipment, Room


def create_initial_data():
    # Criar roles/perfis
    roles_data = [
        {'name': 'convidado', 'description': 'Apenas visualização', 
         'can_make_reservations': False, 'has_priority': False,
         'can_approve_reservations': False, 'can_import_data': False,
         'can_manage_rooms': False, 'can_manage_equipment': False,
         'can_manage_buildings': False, 'can_manage_users': False},
        
        {'name': 'aluno', 'description': 'Pode reservar salas',
         'can_make_reservations': True, 'has_priority': False,
         'can_approve_reservations': False, 'can_import_data': False,
         'can_manage_rooms': False, 'can_manage_equipment': False,
         'can_manage_buildings': False, 'can_manage_users': False},
        
        {'name': 'docente', 'description': 'Prioridade nas reservas',
         'can_make_reservations': True, 'has_priority': True,
         'can_approve_reservations': False, 'can_import_data': False,
         'can_manage_rooms': False, 'can_manage_equipment': False,
         'can_manage_buildings': False, 'can_manage_users': False},
        
        {'name': 'secretariado', 'description': 'Aprova reservas e gere conflitos',
         'can_make_reservations': True, 'has_priority': True,
         'can_approve_reservations': True, 'can_import_data': True,
         'can_manage_rooms': False, 'can_manage_equipment': False,
         'can_manage_buildings': False, 'can_manage_users': False},
        
        {'name': 'administrador', 'description': 'Acesso total',
         'can_make_reservations': True, 'has_priority': True,
         'can_approve_reservations': True, 'can_import_data': True,
         'can_manage_rooms': True, 'can_manage_equipment': True,
         'can_manage_buildings': True, 'can_manage_users': True},
    ]
    
    for role_data in roles_data:
        Role.objects.get_or_create(name=role_data['name'], defaults=role_data)
    
    # Criar edifícios
    buildings = [
        {'name': 'Colégio do Espírito Santo', 'address': 'Largo dos Colegiais, 2'},
        {'name': 'Colégio Mateus de Aranda', 'address': 'Rua da Universidade, 1'},
        {'name': 'Pólo da Mitra', 'address': 'Estrada da Mitra'},
        {'name': 'Complexo Desportivo', 'address': 'Avenida da Universidade'},
    ]
    
    for building_data in buildings:
        Building.objects.get_or_create(name=building_data['name'], defaults=building_data)
    
    # Criar equipamentos
    equipment_list = [
        'Projetor', 'Quadro Branco', 'WiFi', 'Sistema de Som',
        'Computadores', 'Ar Condicionado', 'Videoconferência', 'Quadro Interativo'
    ]
    
    for equip_name in equipment_list:
        Equipment.objects.get_or_create(name=equip_name)
    
    demo_users = [
        {
            'email': 'admin@uevora.pt',
            'username': 'admin',
            'first_name': 'Administrador',
            'last_name': 'Sistema',
            'role': 'administrador',
            'is_superuser': True,
            'is_staff': True,
        },
        {
            'email': 'secretariado@uevora.pt',
            'username': 'secretariado',
            'first_name': 'Secretariado',
            'last_name': 'Academico',
            'role': 'secretariado',
            'is_staff': True,
        },
        {
            'email': 'professor@uevora.pt',
            'username': 'professor',
            'first_name': 'Professor',
            'last_name': 'Demo',
            'role': 'docente',
        },
        {
            'email': 'aluno@alunos.uevora.pt',
            'username': 'aluno',
            'first_name': 'Aluno',
            'last_name': 'Demo',
            'role': 'aluno',
        },
        {
            'email': 'convidado@uevora.pt',
            'username': 'convidado',
            'first_name': 'Convidado',
            'last_name': 'Demo',
            'role': 'convidado',
        },
    ]

    for user_data in demo_users:
        role = Role.objects.get(name=user_data.pop('role'))
        user, created = User.objects.get_or_create(
            email=user_data['email'],
            defaults={**user_data, 'role': role}
        )
        if created or not user.has_usable_password():
            user.set_password('admin123')
            user.save()
    
    print("Dados iniciais criados com sucesso!")


if __name__ == '__main__':
    create_initial_data()
