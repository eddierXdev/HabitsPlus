# LifeOS

Aplicación de escritorio para seguir hábitos, rutinas, objetivos y estadísticas con un sistema de progresión tipo RPG (XP, niveles y rachas).

## Stack

- Python 3.12+
- Flet (interfaz)
- SQLAlchemy 2 + SQLite
- pytest (pruebas)
- Proveedores de IA intercambiables (implementaciones locales de ejemplo)

Las dependencias opcionales para trabajo futuro (API HTTP, gráficos, migraciones y configuración por `.env`) están declaradas como extras en `pyproject.toml`.

## Estructura

```
app/
  ai/          # Contrato de proveedores de IA y proveedores de ejemplo
  database/    # Motor SQLAlchemy, sesiones e inicialización del esquema
  models/      # Modelos ORM (hábitos, rutinas, objetivos, usuario, estadísticas)
  screens/     # Pantallas Flet (dashboard, hábitos, rutinas, estadísticas, objetivos, perfil)
  services/    # Lógica de dominio y acceso a datos
  utils/       # Utilidades (manejo de errores en handlers)
  config.py    # Configuración por variables de entorno
  main.py      # Punto de entrada de la aplicación
main.py        # Alias de compatibilidad
tests/         # Pruebas automatizadas
```

## Requisitos funcionales

- Dashboard con nivel, XP, racha, objetivos y progreso.
- Pantallas de rutinas, hábitos, estadísticas, objetivos y perfil.
- Sistema RPG basado en XP por hábito completado.
- IA motivacional con proveedores intercambiables.
- Persistencia local en SQLite.

## Instalación

Solo runtime:

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

Para desarrollo (incluye pytest):

```bash
pip install -r requirements-dev.txt
```

También puedes instalar el proyecto como paquete con extras:

```bash
pip install -e ".[dev]"
# extras disponibles: dev, api, charts, migrations
```

## Ejecución

```bash
python main.py
# o, si instalaste el paquete:
lifeos
```

Por defecto abre la interfaz en el navegador. Para usar la ventana de escritorio:

```bash
set LIFEOS_VIEW=desktop
python main.py
```

Cuando la app está empaquetada (PyInstaller) usa el modo escritorio automáticamente.

## Configuración

Variables de entorno disponibles:

| Variable | Valor por defecto | Descripción |
| --- | --- | --- |
| `LIFEOS_APP_NAME` | `LifeOS` | Nombre visible de la app |
| `LIFEOS_DB_URL` | `sqlite:///<ruta de la app>/lifeos.db` | URL de SQLAlchemy |
| `LIFEOS_DEBUG` | `0` | `1` activa el echo SQL |
| `LIFEOS_VIEW` | `browser` / `desktop` | Modo de ventana de Flet |

La base de datos se guarda junto al ejecutable (empaquetado) o en la raíz del repositorio (desde fuente), sin depender del directorio desde el que se lance la app.

## Pruebas

```bash
python -m pytest -v
```

Las pruebas usan su propia base de datos (`test_lifeos.db`), recrean las tablas antes de cada prueba y se niegan a ejecutarse contra otra base de datos, por lo que nunca tocan `lifeos.db`.

## Empaquetado

El archivo `LifeOS.spec` está versionado para builds reproducibles:

```bash
pyinstaller LifeOS.spec
```

El ejecutable se genera en `dist/`.

## Estado actual

La estructura modular, la capa de servicios, la persistencia y las pantallas principales están implementadas. Los proveedores de IA son ejemplos locales: aún no realizan llamadas reales a APIs externas.
