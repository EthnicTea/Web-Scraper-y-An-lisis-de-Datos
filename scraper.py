from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.by import By
from selenium.common.exceptions import StaleElementReferenceException

import time
import pandas as pd

def scraper(cantidad_resultados, precio_maximo, fecha_desde, fecha_hasta): #(cantidad_resultados)

    # Abrir navegador 
    # La web suele tardar unos segundos en dar respuestas
    options = Options()
    options.add_argument('window-size=1080,720') 
    driver = webdriver.Edge(options=options)

    # Abrir y esperar pagina
    driver.get("https://autosusados.cl/vehiculos")
    time.sleep(3) # Es recomendable dar tiempo para la ejecucion de cada accion

    # Elegir y cargar filtros
    precio_hasta = '//*[@id="page-wrap"]/div/div[1]/div[1]/section/form/div/div[2]/div[2]/input[2]'
    driver.find_element(By.XPATH,precio_hasta).send_keys(str(precio_maximo))
    time.sleep(3)

    antiguedad_desde = Select(driver.find_element(By.XPATH,'//*[@id="SearchFilter_filterYearInitial__q8QIM"]'))
    antiguedad_desde.select_by_visible_text(str(fecha_desde))
    time.sleep(3)

    antiguedad_hasta = Select(driver.find_element(By.XPATH,'//*[@id="SearchFilter_filterYearLast__pJxCi"]'))
    antiguedad_hasta.select_by_visible_text(str(fecha_hasta))
    time.sleep(3)

    # Buscar
    ruta_boton = '//*[@id="page-wrap"]/div/div[1]/div[1]/section/form/button'
    boton_buscar = driver.find_element(By.XPATH, ruta_boton)

    # Ejecutar con javascript!
    driver.execute_script("arguments[0].click();", boton_buscar)

    # Hacer scroll down
    vehiculos_encontrados = 0

    # Lógica del scroll
    while vehiculos_encontrados < cantidad_resultados:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);") # Bajamos hasta el final.
        time.sleep(2) # Esperamos
        
        # Tomamos ese número que nos sirve para saber cuantos vehículos se están mostrando.
        mostrando = driver.find_element(By.XPATH,'//*[@id="ResultsControls_results-section__DrCa2"]/div/div/p/strong[1]') 
        vehiculos_encontrados = int(mostrando.text) # Pasamos a interger
        
        print(f"{vehiculos_encontrados} vehículos cargados") # Solo debug

    # Sacar informacion de cada cuadro
    cuadros = driver.find_elements(By.CLASS_NAME, 'PostCard_postCard__Tz4gy ')
    resultados = []

    print(f"Iniciando extracción de {len(cuadros)} vehículos...")

    for i in range(len(cuadros)):
        intentos = 0
        while intentos < 3: 
            try:
                cuadros_frescos = driver.find_elements(By.CLASS_NAME, 'PostCard_postCard__Tz4gy ')
                cuadro = cuadros_frescos[i] # 2. Seleccionamos el que nos toca ahora
                
                marca = cuadro.find_element(By.XPATH,'div[2]/span').text # El HTML de la página tiene el texto completo, se separa con "span"
                
                # Armamos el diccionario
                resultados.append({
                    'Marca': marca,
                    'Modelo': cuadro.find_element(By.XPATH,'div[2]').text.replace(marca+' ',''), # MAZDA CX-5, PERO, quita el "MAZDA ", y deja el CX-5
                    'Precio': cuadro.find_element(By.XPATH,'h4[1]').text,
                    'Anio': int(cuadro.find_element(By.XPATH,'ul/li[1]').text), # Adquiere el año de la lista desordenada...
                    'Transmision': cuadro.find_element(By.XPATH,'ul/li[2]').text,
                    'Combustible': cuadro.find_element(By.XPATH,'ul/li[3]').text,
                    'kilometraje': cuadro.find_element(By.XPATH,'ul/li[4]').text
                })
                
                # Si todo salió bien, rompemos el while de intentos y pasamos al siguiente auto
                break 
                
            except StaleElementReferenceException:
                print(f"La tarjeta {i} se actualizó (Stale). Reintentando... ({intentos + 1}/3)")
                time.sleep(1) # Le damos 1 segundo a la página para que se calme
                intentos += 1
                
        if intentos == 3:
            print(f"Nos saltamos el vehículo {i} después de 3 intentos fallidos.")

    print("Fin del proceso")
    
    # Almacenar en un dataframe
    data = pd.DataFrame(resultados)
    data.to_csv('a-usados.csv', index=False, encoding='utf-8-sig')
    print("Archivos guardados y exportados")

    return data 

# data = scraper(200)

# def scraper(cantidad_resultados, tipo_vehiculo, precio_maximo, region)
# data = scraper(200, 'Suv / Station Wagon', 20000000, 'Metropolitana')

# scraper(cantidad_resultados, precio_maximo, fecha_desde, fecha_hasta)
data = scraper(200, 30000000, "2012", "2018")