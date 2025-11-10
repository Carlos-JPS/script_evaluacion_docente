import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv

# --- CARGAR CREDENCIALES ---
load_dotenv()
RUT = os.getenv("RUT")
CLAVE = os.getenv("CLAVE")

# --- CONFIGURACIÓN NAVEGADOR ---
driver = webdriver.Firefox()  # o webdriver.Chrome()
driver.maximize_window()
wait = WebDriverWait(driver, 10)

# --- LOGIN ---
driver.get("https://intranet.ufro.cl/index.php")
time.sleep(2)
driver.find_element(By.ID, "POPUSERNAME").send_keys(RUT)
driver.find_element(By.ID, "XYZ").send_keys(CLAVE)
driver.execute_script("Enviar2()")
time.sleep(4)

# --- ESPERAR REDIRECCIÓN A PORTADA ---
driver.get("https://intranet.ufro.cl/portada.php")
time.sleep(2)

# --- DESPLEGAR MENÚ "ALUMNO" Y CLICK EN "EVALUACIÓN" ---
driver.execute_script("DespliegaMenu('mnu_1',1,'https://intranet.ufro.cl/',1,'N',0);")
time.sleep(1)
link_eval = driver.find_element(By.XPATH, "//div[@id='mnu_1']//a[contains(@onmouseover,'Evaluación')]")
link_eval.click()
time.sleep(2)

# --- CLICK EN "Pincha AQUI" ---
pincha_aqui = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Pincha AQUI")))
pincha_aqui.click()
time.sleep(3)

# --- FUNCIONES AUXILIARES ---
def get_responder_links():
    links = driver.find_elements(By.PARTIAL_LINK_TEXT, "Responder")
    if not links:
        links = driver.find_elements(By.XPATH, "//input[contains(@value, 'Responder')]")
    if not links:
        links = driver.find_elements(By.XPATH, "//button[contains(text(), 'Responder')]")
    return links

# --- PROCESAR EVALUACIONES ---
links = get_responder_links()
print(f"Se encontraron {len(links)} evaluaciones pendientes.")

for i in range(len(links)):
    links = get_responder_links()  # recapturar cada vez
    if i >= len(links):
        break
    link = links[i]
    try:
        driver.execute_script("arguments[0].scrollIntoView();", link)
        link.click()
        time.sleep(3)  # esperar que cargue JS

        # --- MARCAR PREGUNTAS 1–24 COMO "Muy de acuerdo / Muy Bueno" ---
        radios = driver.find_elements(By.CSS_SELECTOR, "input[type='radio'][name^='Formulario']")
        for radio in radios:
            name = radio.get_attribute("name")
            if name in ["Formulario[d245808_25]", "Formulario[d245808_26]", "Formulario[d245808_27]"]:
                continue  # se marcan aparte
            try:
                if radio.get_attribute("value") == "5":
                    driver.execute_script("arguments[0].scrollIntoView();", radio)
                    radio.click()
                    time.sleep(0.05)
            except:
                pass
        
        # TODO Solucionar que pregunta 26 y 27 no se marcan correctamente

        # --- PREGUNTA 26 (promedio: 4,0 - 5,4) ---
        try:
            promedio = driver.find_element(By.CSS_SELECTOR, "input[name='Formulario[d245808_25]'][value='3']")
            driver.execute_script("arguments[0].scrollIntoView();", promedio)
            promedio.click()
        except:
            print("⚠️ No se pudo marcar la pregunta 26")

        # --- PREGUNTA 27 (asistencia: 76 - 100%) ---
        try:
            asistencia = driver.find_element(By.CSS_SELECTOR, "input[name='Formulario[d245808_26]'][value='4']")
            driver.execute_script("arguments[0].scrollIntoView();", asistencia)
            asistencia.click()
        except:
            print("⚠️ No se pudo marcar la pregunta 27")



        # --- LLENAR COMENTARIOS ---
        comentarios = ["dp_ed05_1", "dp_ed05_2", "dp_ed05_3"]
        for campo in comentarios:
            try:
                area = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.ID, campo))
                )
                area.clear()
                area.send_keys("todo bien")
            except:
                pass

        # --- REINGRESAR CREDENCIALES ---
        try:
            driver.find_element(By.ID, "USUARIO").send_keys(RUT)
            driver.find_element(By.ID, "CLAVE").send_keys(CLAVE)
        except:
            pass

        # --- GRABAR FORMULARIO ---
        time.sleep(1)
        driver.execute_script("Grabar();")
        print(f"✅ Evaluación {i+1} enviada correctamente.")

        # --- VOLVER A LISTA DE EVALUACIONES ---
        time.sleep(2)
        driver.get("https://intranet.ufro.cl/alumno/ver_evaluacion.php")
        time.sleep(2)

    except Exception as e:
        print(f"⚠️ Error en evaluación {i+1}: {e}")
        driver.get("https://intranet.ufro.cl/alumno/ver_evaluacion.php")
        time.sleep(2)

print("\n🎉 Todas las evaluaciones procesadas.")
driver.quit()
