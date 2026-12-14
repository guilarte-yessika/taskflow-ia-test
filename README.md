## Clonar repositorio	
git clone URL_DEL_REPOSITORIO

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

## Ejecutar todas las pruebas	
python -m pytest tests/ -v

## Ejecutar pruebas de interfaz	
python -m pytest tests/ui/ -v

## Generar cobertura	
python -m pytest tests/ --cov=models --cov=services --cov=routes --cov-report=html