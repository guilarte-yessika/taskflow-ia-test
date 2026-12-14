## Clonar repositorio	
git clone https://github.com/guilarte-yessika/taskflow-ia-test.git

## Acceder al Directorio del Proyecto 
cd taskflow-ia-test

## Crear entorno virtual	
python -m venv venv

## Activar entorno en PowerShell	
.\venv\Scripts\Activate.ps1

## Instalar aplicación	
python -m pip install -r requirements.txt

## Instalar dependencias de pruebas	
python -m pip install -r requirements-test.txt

## Instalar Chromium	
python -m playwright install chromium

## Ejecutar Pruebas Unitarias
python -m pytest tests/test_model_tarea.py tests/test_service_tarea.py -v

## Ejecutar Pruebas de integración
python -m pytest tests/test_api_tasks.py -v

## Ejecutar pruebas de interfaz	
python -m pytest tests/ui/ -v

## Ejecutar todas las pruebas	
python -m pytest tests/ -v

## Generar cobertura	
python -m pytest tests/ --cov=models --cov=services --cov=routes --cov-report=html

## Consulta del informe HTML de cobertura
start htmlcov/index.html
