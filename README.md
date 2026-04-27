# Servicio 1 - Consultoría inmobiliaria

## Tecnologías utilizadas
- Python
- HTTP REST (Sin frameworks, solo bibliotecas estándar)
- MySQL

Se seleccionó esta tecnología para cumplir con el requisito de Habi para la prueba técnica.

## Arquitectura y enfoque
Decidi implementar un diseño de tres capas (Dominio, Negocio, Infraestructura) para garantizar el desacoplamiento, la inyeccion de dependencias y siguiendo la regla de dependencia. La capa de Dominio se mantuvo pura, sin dependencias de frameworks ni bases de datos, siguiendo los principios de la Arquitectura Limpia.

### Inmutabilidad con dataclasses
Decidi usar dataclases para representar las entidades del dominio con el decorador frozen para garantizar la inmutabilidad, lo que mejora la seguridad y la predictibilidad del código, asegurandose de que cada vez que se necesite modificar una entidad, se deba crear una nueva instancia, lo que facilita el seguimiento de cambios y evita efectos secundarios no deseados.


## Desafíos técnicos:
Debido a la restricción de no usar frameworks web (como FastAPI o Flask), se desarrolló un servidor HTTP robusto utilizando únicamente la biblioteca estándar de Python (http.server), integrando manualmente la validación de esquemas con Pydantic.

# Servicio 2 - Me gusta

## Diagrama de relación de entidades
Puede encontrar el archivo de relación de entidades en [service-2-likes/likes-feature-ER-habi-test.drawio](service-2-likes/likes-feature-ER-habi-test.drawio)

## Extensión SQL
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

## Justificación del diseño

### Escalabilidad y normalización
He decidido usar una tabla asociativa que cumple con la Tercera Forma Normal (3FN), eliminando redundancias, ya que al definir una clave primaria compuesta (user_id, property_id), se garantiza la unicidad de la acción por usuario (un usuario solo puede dar "Me gusta" a la misma publicación una vez) sin necesidad de lógica adicional en la capa de aplicación, lo que protege la integridad de los datos directamente en el motor de la base de datos.

### Optimización de consultas

He incluido un campo `created_at` para satisfacer el requisito de negocio de un "historial completo". Además, crear un índice en `user_id` garantiza que consultar los "me gusta" de un usuario específico sea eficiente (O(log n) en lugar de O(n)), incluso si la tabla crece hasta alcanzar millones de registros. El uso de `ON DELETE CASCADE` garantiza que, si se elimina un usuario o una propiedad, el registro de "me gusta" no quede huérfano, manteniendo así la base de datos limpia.

# Tarea 2 - Algoritmo
Decidí implementar un algoritmo de ordenación por conteo para garantizar una complejidad temporal de $O(n)$ dado el rango limitado de datos (1-9).



# English
## Service 1 - Real estate consultation


## Stack
- Python
- Http Rest (No frameworks, only standard libraries)
- MySQL

The previous stack was selected to achive with the habi requirement for the technical test.

## Architecture
A three-tier design (Domain, Business, Infrastructure) was implemented to ensure decoupling. The Domain tier was kept pure, without dependencies on frameworks or databases, following Clean Architecture principles.

## Technical Challenges:
Due to the restriction of not using web frameworks (such as FastAPI or Flask), develop a robust HTTP server using only the Python standard library (http.server), manually integrating scheme validation with Pydantic.



# Service 2 - Likes

## Entity relationship diagram
You can find the entity relationship file in [service-2-likes/likes-feature-ER-habi-test.drawio](service-2-likes/likes-feature-ER-habi-test.drawio)

## SQL Extension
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

Index to optimize the query of the history by user (from O(n) to O(log n))
```sql
CREATE INDEX idx_user_likes ON property_like(user_id);
```

## Design justification

### Scalability and Normalization
I have decided to use an associative table complying with Third Normal Form (3NF), eliminating redundancies since by defining a composite primary key (user_id, property_id), the uniqueness of the action per user is guaranteed (a user can only like the same post once) without the need for additional logic in the application layer, which protects the integrity of the data directly in the database engine.

### Query Optimization

I've included a `created_at` field to satisfy the business requirement for a "full history". Additionally, creating an index on `user_id` ensures that querying a specific user's "likes" is efficient (O(log n) instead of O(n)), even if the table grows to millions of records. Using `ON DELETE CASCADE` guarantees that if a user or property is deleted, the "like" record isn't orphaned, keeping the database clean.


# Task 2 - Algorithm
I decided to implement a Counting Sort algorithm to guarantee a time complexity of $O(n)$ given the limited range of data (1-9)".


# DB optimizations
Es necesario crear una vista en la base de datos que una las tablas `property`, `status_history` y `status` para filtrar solo las propiedades con los estados visibles (pre_venta, en_venta, vendido). Esta vista permitirá obtener las propiedades con un simple query a la vista, mejorando el rendimiento y reduciendo la complejidad de la consulta.

This is a complex query that can be optimized by creating a view in the database that already joins these tables and filters by the correct statuses. This way, we can fetch the properties with a simple query to the view, improving performance and reducing complexity in the application layer.