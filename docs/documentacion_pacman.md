## 02 Config

### Descripción
La clase `Config` almacena los valores de configuración del juego Pac-Man.
Se utiliza el decorador @dataclass para evitar tener que escribir manualmente el método __init__. Se utiliza frozen=True para impedir que los valoresde configuración puedan modificarse después de crear el objeto.

| Elemento | Qué es |
|---|---|
| `lives` | Vidas con las que empieza la partida. |
| `points_per_pacgum`, `points_per_super_pacgum`, `points_per_ghost` | Puntos que se consiguen al comer cada elemento. |
| `seed` | Semilla del primer laberinto (el resto son aleatorios). |
| `level_max_time` | Tiempo máximo en segundos por nivel. |
| `levels` | Lista de niveles; cada uno está formado por `(ancho, alto)`. |
| `highscore_filename` | Archivo donde se guardan las mejores puntuaciones. |
| `__init__` (generado) | Constructor que recibe los 8 campos por nombre. |
| `__repr__` y `__eq__` (generados) | Métodos para imprimir el objeto (`print(config)`) y compararlo. |
| `frozen=True` | Impide modificar o reasignar un campo después de crear el objeto. |

### Ejemplo de uso
```py
config = Config(
    lives=3,
    points_per_pacgum=10,
    points_per_super_pacgum=50,
    points_per_ghost=200,
    seed=123,
    level_max_time=60,
    levels=[(10, 5), (15, 8)],
    highscore_filename="highscores.txt"
)
```

## 02 ConfigLoader
Convierte un archivo cualquiera, y puede venir roto, en un `Config` siempre válido, y el resto del juego solo conoce al `Config`.

| Función | Qué hace |
|---|---|
| `_warn(message)` | No está en laa clase, es una función del módulo. Imprime `[Warning] ...`. Todos los avisos pasan por ahí. |
| `load_config(file_path)` | **La única pública que usa el juego.** Llama a `_read_config` dentro de un `try`. Si pasa algo imprevisto, avisa y devuelve el config por defecto. Nunca lanza excepciones. |
| `_read_config(file_path)` | Hace el trabajo real: abre el archivo, comprueba el tamaño, quita comentarios, convierte el JSON y valida cada clave. |
| `remove_comments(content)` | Quita las líneas que empiezan por `#`, porque el JSON estándar no admite comentarios. |
| `_default_config()` | Construye un `Config` entero con los valores por defecto. Se usa cuando el archivo falta o está roto. |
| `_get_int(data, key, default, minimum, maximum)` | Lee un número: si falta, no es entero (ni `true`) o está fuera de rango, avisa y devuelve el valor por defecto. |
| `_get_str(data, key, default)` | Lo mismo para el nombre del archivo de highscore: debe ser texto no vacío, de 255 caracteres como mucho y sin el carácter nulo. |
| `_get_levels(data)` | Lee la lista de niveles: comprueba que es una lista, corta a 100 y salta los inválidos. Si ninguno vale, usa los de por defecto. |
| `_parse_level(level)` | Valida **un** nivel (`[w, h]` o `{"width", "height"}`, de 5 a 50) y lo devuelve como tupla, o `None` si no vale. |


## 03 MazeLoader