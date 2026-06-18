import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# 1. Configuración inicial
num_usuarios = 30
dias_simulacion = 300 # Aprox 10 meses
fecha_inicio = datetime(2025, 1, 1)

# Usamos los nombres exactos que devuelve la API de Strava
deportes_disponibles = ['Run', 'Ride', 'Swim', 'Hike', 'Walk', 'Yoga', 'WeightTraining', 'TrailRun']
niveles_forma = ['Bajo', 'Medio', 'Alto']

# 2. Generar Perfiles de Usuario
usuarios = []
for _ in range(num_usuarios):
    forma = random.choices(niveles_forma, weights=[30, 50, 20], k=1)[0]
    
    # ID numérico aleatorio estilo Strava (ej: 46467032)
    strava_id = random.randint(10000000, 99999999)
    
    # Asignar hobbies principales basados en el estado de forma
    if forma == 'Alto':
        prob_entreno = 0.7  # Entrena el 70% de los días
        deportes = random.sample(['Run', 'Ride', 'TrailRun', 'Swim'], 2)
    elif forma == 'Medio':
        prob_entreno = 0.4  # Entrena el 40% de los días
        deportes = random.sample(['Run', 'Ride', 'WeightTraining', 'Yoga'], 2)
    else:
        prob_entreno = 0.2  # Entrena el 20% de los días
        deportes = random.sample(['Hike', 'Walk', 'Yoga', 'Ride', 'WeightTraining'], 2)
        
    usuarios.append({
        'id_usuario': strava_id,
        'perfil_forma': forma,
        'prob_entreno': prob_entreno,
        'deportes': deportes
    })

# 3. Función para generar una actividad lógica
def generar_actividad(usuario, fecha):
    deporte = random.choice(usuario['deportes'])
    forma = usuario['perfil_forma']
    
    distancia = 0.0
    duracion = 0.0
    desnivel = 0
    
    if deporte in ['Run', 'TrailRun']:
        if forma == 'Alto':
            distancia = round(random.uniform(8.0, 21.0), 2)
            minutos_por_km = random.uniform(4.0, 5.0)
        elif forma == 'Medio':
            distancia = round(random.uniform(5.0, 12.0), 2)
            minutos_por_km = random.uniform(5.0, 6.5)
        else:
            distancia = round(random.uniform(2.0, 5.0), 2)
            minutos_por_km = random.uniform(6.5, 8.5)
            
        duracion = round(distancia * minutos_por_km, 1)
        desnivel = random.randint(10, 200) if deporte == 'Run' else random.randint(200, 1000)
        
    elif deporte == 'Ride':
        if forma == 'Alto':
            distancia = round(random.uniform(50.0, 120.0), 2)
            velocidad = random.uniform(28.0, 35.0)
        elif forma == 'Medio':
            distancia = round(random.uniform(20.0, 60.0), 2)
            velocidad = random.uniform(20.0, 27.0)
        else:
            distancia = round(random.uniform(10.0, 25.0), 2)
            velocidad = random.uniform(12.0, 18.0)
            
        duracion = round((distancia / velocidad) * 60, 1)
        desnivel = random.randint(50, 1500)
        
    else: # Deportes sin distancia (WeightTraining, Yoga) o lentos (Hike, Walk)
        duracion = round(random.uniform(30.0, 90.0), 1)
        if deporte in ['Hike', 'Walk']:
            velocidad_caminata = random.uniform(3.0, 6.0) if deporte == 'Walk' else random.uniform(2.0, 4.0)
            distancia = round(duracion / 60 * velocidad_caminata, 2)
            desnivel = random.randint(100, 800) if deporte == 'Hike' else random.randint(0, 100)
        elif deporte == 'Swim':
            distancia = round(random.uniform(1.0, 3.0), 2)
            desnivel = 0

    # Formatear el deporte tal como sale en la imagen de ejemplo (ej: root='Ride')
    formato_deporte = f"root='{deporte}'"
    
    # Formatear la fecha a DD/MM/YYYY
    formato_fecha = fecha.strftime('%d/%m/%Y')

    return [usuario['id_usuario'], formato_fecha, formato_deporte,
            distancia, duracion, desnivel]

# 4. Simulación diaria
actividades = []
for dia in range(dias_simulacion):
    fecha_actual = fecha_inicio + timedelta(days=dia)
    
    for user in usuarios:
        # Decidir si el usuario entrena ese día
        if random.random() < user['prob_entreno']:
            actividades.append(generar_actividad(user, fecha_actual))

# 5. Exportar a DataFrame y CSV
columnas = ['id_usuario', 'fecha', 'deporte', 'distancia_km', 
            'duracion_min', 'desnivel_m']

df_strava = pd.DataFrame(actividades, columns=columnas)

# Ordenar por id_usuario y luego por fecha (convertida a datetime para ordenar correctamente)
df_strava['fecha_dt'] = pd.to_datetime(df_strava['fecha'], format='%d/%m/%Y')
df_strava = df_strava.sort_values(by=['id_usuario', 'fecha_dt']).drop('fecha_dt', axis=1).reset_index(drop=True)

# Guardar el archivo
df_strava.to_csv('dataset_strava_simulado.csv', index=False, encoding='utf-8')
print(f"Dataset generado con éxito. Total de actividades: {len(df_strava)}")