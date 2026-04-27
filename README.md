
# Tarea 1
## Servicio 1 - Consultoría inmobiliaria

### Inicio del servicio
1. Asegúrate de crear un entorno virtual e instalar las dependencias necesarias (pydantic, mysql-connector-python).
2. Crea el archivo .venv en el directorio /service-1-real-estate-consultation/.venv
3. Crea las variables de entorno para la conexión a la base de datos 
```
DB_HOST
DB_PORT
DB_USER
DB_PASSWORD
DB_NAME
```
4. Ejecuta el script de inicializacion [start_server.py](service-1-real-estate-consultation/start_server.py) para iniciar el servidor HTTP en el puerto 8000 y el front end en el puerto 9000.
```python
python service-1-real-estate-consultation/start_server.py
```
5. Accede a la aplicación a través de tu navegador en http://localhost:9000

### Tecnologías utilizadas
- Python
- HTTP REST (Sin frameworks, solo bibliotecas estándar)
- MySQL

Se seleccionó esta tecnología para cumplir con el requisito de Habi para la prueba técnica.

### Arquitectura y enfoque
Decidi implementar un diseño de tres capas (Dominio, Negocio, Infraestructura) para garantizar el desacoplamiento, la inyeccion de dependencias y siguiendo la regla de dependencia. La capa de Dominio se mantuvo pura, sin dependencias de frameworks ni bases de datos, siguiendo los principios de la Arquitectura Limpia.

### Inmutabilidad con dataclasses
Decidi usar dataclases para representar las entidades del dominio con el decorador frozen para garantizar la inmutabilidad, lo que mejora la seguridad y la predictibilidad del código, asegurandose de que cada vez que se necesite modificar una entidad, se deba crear una nueva instancia, lo que facilita el seguimiento de cambios y evita efectos secundarios no deseados.


### Desafíos técnicos:
Debido a la restricción de no usar frameworks web (como FastAPI o Flask), se desarrolló un servidor HTTP robusto utilizando únicamente la biblioteca estándar de Python (http.server), integrando manualmente la validación de esquemas con Pydantic.

## Servicio 2 - Me gusta

### Diagrama de relación de entidades
Puede encontrar el archivo de relación de entidades en [service-2-likes/likes-feature-ER-habi-test.drawio](service-2-likes/likes-feature-ER-habi-test.drawio)

### Extensión SQL
```sql
CREATE TABLE IF NOT EXISTS property_like (
user_id INT NOT NULL,
property_id INT NOT NULL,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
PRIMARY KEY (user_id, property_id),
CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE,

CONSTRAINT fk_property FOREIGN KEY (property_id) REFERENCES Property(id) ON DELETE CASCADE
);
```

Índice para optimizar la consulta del historial por usuario (de O(n) a O(log n))
```sql
CREATE INDEX idx_user_likes ON property_like(user_id);

```

### Justificación del diseño

#### Escalabilidad y normalización
He decidido usar una tabla asociativa que cumple con la Tercera Forma Normal (3FN), eliminando redundancias, ya que al definir una clave primaria compuesta (user_id, property_id), se garantiza la unicidad de la acción por usuario (un usuario solo puede dar "Me gusta" a la misma publicación una vez) sin necesidad de lógica adicional en la capa de aplicación, lo que protege la integridad de los datos directamente en el motor de la base de datos.

#### Optimización de consultas

He incluido un campo `created_at` para satisfacer el requisito de negocio de un "historial completo". Además, crear un índice en `user_id` garantiza que consultar los "me gusta" de un usuario específico sea eficiente (O(log n) en lugar de O(n)), incluso si la tabla crece hasta alcanzar millones de registros. El uso de `ON DELETE CASCADE` garantiza que, si se elimina un usuario o una propiedad, el registro de "me gusta" no quede huérfano, manteniendo así la base de datos limpia.

# Tarea 2 - Algoritmo
Decidí implementar un algoritmo de ordenación por conteo para garantizar una complejidad temporal de $O(n)$ dado el rango limitado de datos (1-9).


## Justificaciones del diseño

### Escalabilidad y normalizacion
He decidido utilizar una tabla asociativa que cumpla con la Tercera Forma Normal (3FN), eliminando redundancias ya que al definir una clave primaria compuesta (user_id, property_id), se garantiza la unicidad de la acción por usuario (un usuario solo puede dar "me gusta" a la misma publicación una vez) sin necesidad de lógica adicional en la capa de aplicación, lo que protege la integridad de los datos directamente en el motor de la base de datos.


### Optimizacion de consultas
He incluido un campo `created_at` para satisfacer el requisito empresarial de un historial completo. Además, la creación de un índice en `user_id` garantiza que la consulta de los "me gusta" de un usuario específico sea eficiente (O(log n) en lugar de O(n)), incluso si la tabla crece hasta alcanzar millones de registros. El uso de `ON DELETE CASCADE` garantiza que, si se elimina un usuario o una propiedad, el registro de "me gusta" no quede huérfano, manteniendo así la base de datos limpia.


# Extra - Mejorando el modelo de base de datos

En busqueda de mejorar el rendimiento de las consultas, se debera implementar las siguientes optimizaciones en la base de datos:

1. Desnormalizacion de los status actuales (Current State Pattern): Se añadirá una columna current_status_id en la tabla Property para almacenar el estado actual de cada propiedad. Esto permitirá consultas directas sobre el estado sin necesidad de escanear la tabla status_history, mejorando la eficiencia de O(n log n) a O(1) para esta consulta específica.

2. Se debe crear un Trigger en la base de datos que se ejecute cada vez que se inserte un nuevo registro en la tabla status_history. Este Trigger actualizará automáticamente el campo current_status_id en la tabla Property, garantizando la consistencia de los datos sin necesidad de lógica adicional en el backend. Esta consulta debera ser parte de una transacción para asegurar la atomicidad de las operaciones, evitando condiciones de carrera y realizando rollback en caso de errores.

3. Índice Compuesto Cubriente (Covering Index): Se creará un índice compuesto en la tabla status_history que incluya property_id, update_date DESC y status_id. Esto permitirá que las consultas sobre el historial de una propiedad se resuelvan completamente desde el índice, evitando accesos a los bloques de datos mejorando el rendimiento.

4. Índices de Filtrado (Multi-Criteria): Se añadirán índices individuales y compuestos en las columnas de la tabla Property que coinciden con los filtros de la API (year, city). Esto evitará los "Full Table Scans" cuando los usuarios busquen propiedades por ciudad o año de construcción, permitiendo que la base de datos acceda directamente a los registros relevantes y reduciendo el uso de CPU e I/O., la complejidad de estas consultas pasará de O(n) a O(log n) gracias a los índices.

5. Particionamiento de la tabla status_history: Si el volumen de datos en status_history crece significativamente, se podría considerar particionar esta tabla por property_id o por rangos de fechas. Esto mejorará el rendimiento de las consultas al reducir la cantidad de datos que el motor de base de datos necesita escanear para recuperar el historial de una propiedad específica.

6. Se debera desnormalizar la relacion entre property y ciudad creando una tabla city y una tabla intermedia property_city con un campo city_id y un campo property_id, esto permitira realizar consultas mas eficientes sobre la ciudad de las propiedades sin necesidad de escanear toda la tabla property, mejorando el rendimiento de las consultas que filtran por ciudad. Y a su vez mejorando la consistencia de los datos al evitar la duplicación de nombres de ciudades en la tabla property, lo que reduce el riesgo de errores tipográficos y facilita la gestión de las ciudades en la base de datos.