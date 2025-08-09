import time
import logging
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# Suprimir logs de Selenium y urllib3 para una salida más limpia
logging.getLogger('selenium').setLevel(logging.WARNING)
logging.getLogger('urllib3').setLevel(logging.WARNING)


class SimpleUserRegistration:
    """
    Scraper simplificado para registro básico de usuarios usando Browserless.
    Solo registra: producto, usuario y teléfono.
    """
    def __init__(self, form_url: str, headless: bool = True):
        """
        Constructor de la clase. Prepara la configuración para el navegador remoto con Browserless.
        
        Args:
            form_url (str): La URL del formulario de Google a rellenar.
            headless (bool): Si el navegador debe ejecutarse en modo headless (sin interfaz gráfica).
                             Por defecto es True para eficiencia.
        """
        self.form_url = form_url
        self.driver = None  # El driver se inicializa a None, se creará al llamar a .start_browser()
        self.headless = headless
        self.wait = None    # WebDriverWait también se inicializará junto con el driver

        print("🚀 Instancia de SimpleUserRegistration creada.")

    def _get_chrome_options(self) -> webdriver.ChromeOptions:
        """
        Método interno para configurar y retornar las opciones del driver de Chrome para Browserless.
        """
        chrome_options = webdriver.ChromeOptions()
        
        # Configuración del token de Browserless
        chrome_options.set_capability('browserless:token', os.environ['BROWSERLESS_API_TOKEN'])
        
        # Configuraciones básicas optimizadas
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-features=TranslateUI")
        chrome_options.add_argument("--metrics-recording-only")
        chrome_options.add_argument("--mute-audio")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-plugins")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-ipc-flooding-protection")
        
        if self.headless:
            chrome_options.add_argument("--headless")
        
        # Suprimir logs específicos que producen ruido
        chrome_options.add_argument("--disable-logging")
        chrome_options.add_argument("--log-level=3")  # Solo errores críticos
        chrome_options.add_argument("--silent")
        
        # Preferencias para evitar notificaciones, geolocalización, etc.
        prefs = {
            "profile.default_content_setting_values": {
                "notifications": 2,  # 1: Allow, 2: Block
                "geolocation": 2,
                "media_stream": 2,
            },
            "profile.default_content_settings.popups": 0, # Bloquear pop-ups
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        # Desactivar logs de automatización y extensiones
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        return chrome_options

    def start_browser(self):
        """
        Inicializa y abre el navegador Chrome remoto con Browserless si aún no está abierto.
        """
        if self.driver is None:
            print("🛠️ Inicializando navegador Chrome remoto con Browserless...")
            
            chrome_options = self._get_chrome_options()
            
            # Usar webdriver remoto con Browserless
            self.driver = webdriver.Remote(
                command_executor=os.environ['BROWSER_WEBDRIVER_ENDPOINT'],
                options=chrome_options
            )
            
            # Inicializar WebDriverWait con la instancia del driver
            self.wait = WebDriverWait(self.driver, 15) 
            print("✅ Navegador Chrome remoto iniciado con Browserless.")
        else:
            print("ℹ️ El navegador ya está iniciado.")
        return self.driver

    def close_browser(self):
        """
        Cierra el navegador Chrome si está abierto.
        """
        if self.driver:
            print("🔚 Cerrando navegador Chrome...")
            self.driver.quit()
            self.driver = None  # Resetea el atributo para indicar que está cerrado
            self.wait = None    # Libera el objeto WebDriverWait
            print("✅ Navegador Chrome cerrado.")
        else:
            print("ℹ️ El navegador ya está cerrado.")

    def _navigate_to_form(self) -> bool:
        """
        Método interno para navegar al formulario de Google.
        """
        if not self.driver:
            print("❌ Error: El navegador no está iniciado. Llama a 'start_browser()' primero.")
            return False
        
        print(f"🔄 Navegando a la URL del formulario: {self.form_url}")
        self.driver.get(self.form_url)
        try:
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "form")))
            print("✅ Formulario cargado.")
            return True
        except Exception as e:
            print(f"❌ Error al cargar el formulario en {self.form_url}: {e}")
            return False

    def register_user(self, producto: str, usuario: str, telefono: str) -> bool:
        """
        Registra un usuario con los datos básicos: producto, usuario y teléfono.
        
        Args:
            producto (str): Nombre del producto/servicio
            usuario (str): Nombre de usuario
            telefono (str): Número de teléfono
            
        Returns:
            bool: True si el registro fue exitoso, False en caso contrario
        """
        if not self.driver:
            print("❌ Error: El navegador no está iniciado. No se puede realizar el registro.")
            return False

        print(f"📝 Registrando - Producto: {producto}, Usuario: {usuario}, Teléfono: {telefono}")

        try:
            # Intenta encontrar y hacer clic en "Enviar otra respuesta" si ya se envió un formulario
            try:
                # Usamos un tiempo de espera más corto aquí, ya que el enlace puede no aparecer siempre
                another_response_link = WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(
                    (By.XPATH, "//a[contains(@href, 'viewform') and (contains(text(), 'Enviar otra respuesta') or contains(text(), 'Submit another response'))]")
                ))
                print("🔄 Encontrado 'Enviar otra respuesta', haciendo click para limpiar el formulario...")
                another_response_link.click()
                time.sleep(2) # Dar tiempo para que el formulario se recargue/limpie
                self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "form"))) # Esperar que el formulario vuelva a cargar
                print("✅ Formulario listo para la siguiente entrada.")
            except:
                # Si el enlace no aparece, asumimos que el formulario ya está en su estado inicial
                print("ℹ️ 'Enviar otra respuesta' no encontrado o no necesario. Verificando URL...")
                # Asegúrate de que estemos en la URL correcta si no se pudo "resetear"
                if not self.driver.current_url.startswith(self.form_url):
                    print("Advertencia: No en la URL esperada, re-navegando...")
                    if not self._navigate_to_form():
                        return False

            # Encontrar los campos de texto
            campos_texto = self.wait.until(EC.presence_of_all_elements_located(
                (By.XPATH, "//input[@type='text' or @type='tel' or @type='number']")
            ))
            
            print(f"🔍 Se encontraron {len(campos_texto)} campos en el formulario")

            if len(campos_texto) >= 3:
                # Rellenar los campos en orden de aparición
                campos_texto[0].clear()
                campos_texto[0].send_keys(producto)
                print(f"📦 Producto: {producto}")
                time.sleep(0.5) # Pequeña pausa para simular interacción humana
                
                campos_texto[1].clear()
                campos_texto[1].send_keys(str(usuario))
                print(f"👤 Usuario: {usuario}")
                time.sleep(0.5)
                
                campos_texto[2].clear()
                campos_texto[2].send_keys(str(telefono))
                print(f"📱 Teléfono: {telefono}")
                time.sleep(0.5)
                
            else:
                print(f"⚠️ Se encontraron {len(campos_texto)} campos, se esperaban al menos 3. No se pudo completar el registro.")
                return False
            
            # Buscar y hacer clic en el botón de envío
            print("🔄 Buscando botón de envío...")
            boton_enviar = None
            
            # Estrategias para encontrar el botón de envío (robustez) - adaptado para inglés y español
            estrategias_boton = [
                "//span[text()='Submit']",
                "//span[text()='Enviar']",
                "//span[text()='Registrar']",
                "//div[@role='button'][contains(., 'Submit')]",
                "//div[@role='button'][contains(., 'Enviar')]",
                "//div[@role='button'][contains(., 'Registrar')]",
                "//div[@role='button'][contains(@aria-label, 'ubmit')]",
                "//div[@role='button'][contains(@aria-label, 'nviar')]",
                "//input[@type='submit']",
                "//button[contains(., 'Submit')]",
                "//button[contains(., 'Enviar')]",
                "//button[contains(., 'Registrar')]"
            ]
            
            for xpath in estrategias_boton:
                try:
                    boton_enviar = self.wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
                    break
                except:
                    continue

            if boton_enviar:
                # Hacer scroll hasta el botón y hacer clic
                self.driver.execute_script("arguments[0].scrollIntoView(true);", boton_enviar)
                time.sleep(1)
                
                try:
                    boton_enviar.click()
                except Exception as click_ex:
                    # En caso de que click() falle, intentar con JavaScript
                    self.driver.execute_script("arguments[0].click();", boton_enviar)
                    print(f"⚠️ Click de botón falló, usando JavaScript. Error: {click_ex}")
                
                print("✅ Registro enviado!")
                
                # Verificar mensaje de confirmación
                try:
                    self.wait.until(EC.presence_of_element_located(
                        (By.XPATH, "//div[contains(text(), 'Se registró tu respuesta.') or contains(text(), 'Tu respuesta se registró') or contains(text(), 'Your response has been recorded')]")
                    ))
                    print("🎉 ¡Confirmación de registro recibida!")
                    return True
                except:
                    print("⚠️ Registro enviado (sin confirmación visual explícita). Asumiendo éxito.")
                    return True
            else:
                print(f"❌ No se encontró botón de envío para el usuario {usuario}")
                return False

        except Exception as e:
            print(f"❌ Error al procesar registro para {usuario}: {e}")
            return False

    def register_multiple_users(self, users_data: list):
        """
        Procesa una lista de usuarios, rellenando y enviando el formulario para cada uno.
        
        Args:
            users_data (list): Lista de diccionarios con las claves 'producto', 'usuario', 'telefono'
        """
        if not self.driver:
            print("❌ Error: El navegador no está iniciado. Llama a 'start_browser()' antes de usar esta función.")
            return
        
        # Asegurarse de que el navegador esté en la URL correcta del formulario antes de empezar el bucle
        if not self._navigate_to_form():
            print("❌ No se pudo iniciar el procesamiento de la lista de usuarios debido a un error de navegación inicial.")
            return

        time.sleep(2) # Pequeña pausa después de la navegación inicial

        print(f"\n--- Iniciando procesamiento de {len(users_data)} usuarios ---")
        successful_registrations = 0
        
        for i, user_data in enumerate(users_data):
            print(f"\n--- Procesando usuario {i+1}/{len(users_data)} ---")
            success = self.register_user(
                producto=user_data.get("producto", "No especificado"),
                usuario=user_data.get("usuario", "No especificado"),
                telefono=user_data.get("telefono", "No especificado")
            )
            
            if success:
                successful_registrations += 1
                print(f"✅ Usuario registrado exitosamente: {user_data.get('usuario')}")
            else:
                print(f"❌ Fallo en el registro del usuario: {user_data.get('usuario')}. Intentando continuar con el siguiente.")
            
            time.sleep(3) # Pausa configurable entre cada envío para evitar detecciones o sobrecarga
        
        print(f"\n--- Procesamiento completado: {successful_registrations}/{len(users_data)} usuarios registrados exitosamente ---")

    def get_screenshot(self, filename: str = "screenshot.png"):
        """
        Toma una captura de pantalla del estado actual del navegador.
        Útil para debugging.
        
        Args:
            filename (str): Nombre del archivo donde guardar la captura
        """
        if self.driver:
            self.driver.save_screenshot(filename)
            print(f"📸 Captura de pantalla guardada como {filename}")
        else:
            print("❌ Error: El navegador no está iniciado.")


def register_simple_user(producto: str, usuario: str, telefono: str, form_url: str = None):
    """
    Función principal para registrar un único usuario de forma simplificada usando Browserless.
    
    Args:
        producto (str): Nombre del producto/servicio
        usuario (str): Nombre de usuario
        telefono (str): Número de teléfono
        form_url (str): URL del formulario (opcional, usa una por defecto)
    
    Returns:
        bool: True si el registro fue exitoso, False en caso contrario
    """
    # URL por defecto del formulario 
    default_form_url = "https://docs.google.com/forms/d/e/1FAIpQLSe-HO8cmMakah1yWzyj6rS_iUNQzb5I2xZJj-rRx-mMt8XfEQ/viewform"
    
    registration_scraper = SimpleUserRegistration(
        form_url=form_url or default_form_url
    )
    
    try:
        print(f"🚀 Iniciando registro de usuario: {usuario}")
        registration_scraper.start_browser()
        
        success = registration_scraper.register_user(
            producto=producto,
            usuario=usuario, 
            telefono=telefono
        )

        if success:
            print(f"✅ Usuario {usuario} registrado exitosamente!")
            return True
        else:
            print(f"❌ Fallo en el registro del usuario {usuario}")
            return False
            
    except Exception as e:
        print(f"❌ Error durante el proceso de registro: {e}")
        return False
    finally:
        registration_scraper.close_browser()


def register_multiple_users_batch(users_data: list, form_url: str = None):
    """
    Función principal para registrar múltiples usuarios en lote usando Browserless.
    Más eficiente que llamar register_simple_user múltiples veces.
    
    Args:
        users_data (list): Lista de diccionarios con claves 'producto', 'usuario', 'telefono'
        form_url (str): URL del formulario (opcional, usa una por defecto)
    
    Example:
        users = [
            {"producto": "Zapatos Nike", "usuario": "juan123", "telefono": "3001234567"},
            {"producto": "Camiseta Adidas", "usuario": "maria456", "telefono": "3009876543"},
        ]
        register_multiple_users_batch(users)
    """
    # URL por defecto del formulario
    default_form_url = "https://docs.google.com/forms/d/e/1FAIpQLSe-HO8cmMakah1yWzyj6rS_iUNQzb5I2xZJj-rRx-mMt8XfEQ/viewform"
    
    registration_scraper = SimpleUserRegistration(
        form_url=form_url or default_form_url
    )
    
    try:
        print(f"🚀 Iniciando registro en lote de {len(users_data)} usuarios")
        registration_scraper.start_browser()
        registration_scraper.register_multiple_users(users_data)
        
    except Exception as e:
        print(f"❌ Error durante el proceso de registro en lote: {e}")
    finally:
        registration_scraper.close_browser()
