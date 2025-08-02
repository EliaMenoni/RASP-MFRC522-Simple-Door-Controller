from mfrc522 import SimpleMFRC522
import RPi.GPIO as GPIO
import pickle
from time import sleep
import logging
from datetime import datetime

# Gestione GPIO per Buzzer
GPIO.setmode(GPIO.BCM)
buzzer_pin = 18
GPIO.setup(buzzer_pin, GPIO.OUT)

# Controller Buzzer
def buzzer(repeate, speed=0.3):
	for _ in range(repeate):
		sleep(0.1)
		GPIO.output(buzzer_pin, GPIO.LOW)
		sleep(speed)
		GPIO.output(buzzer_pin, GPIO.HIGH)

# Carica i dati esistenti da file
def load_data():
	try:
		data = pickle.load(open('[cards.txt path]', 'rb'))
	except:
		data = {}
	return data

# Salva i dati registrati durante l'esecuzione
def save_data(data):
	pickle.dump(data,open('[cards.txt path]', 'wb'))

# Invia il segnale di apertura della porta
def apri_porta():
	pass

# Setup LOG
logging.basicConfig(
    filename='[logfile_path]',
    level=logging.INFO,
    format='%(message)s'  # Lasciamo solo il messaggio, aggiungeremo noi timestamp personalizzato
)

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logging.info(f"{timestamp} {message}")

####################
#    CONTROLLER    #
####################
buzz_on_boot_repeate = 4
buzz_on_boot_speed = 0.1
buzz_on_entering_register_mode = 1
buzz_on_entering_register_mode_speed = 0.1
buzz_on_registration_ok = 3
buzz_on_registration_ok_speed = 0.05

buzz_on_user_ok = 2
buzz_on_user_ok_speed = 0.2

buzz_on_user_ko = 1
buzz_on_user_ko_speed = 1

register_card_id = [ADMIN CARD ID]
second_between_read = 1.5
try:
	data = load_data()
	reader = SimpleMFRC522()
	log("Service READY")
	buzzer(buzz_on_boot_repeate, buzz_on_boot_speed)

	# Ciclo continuo di controllo
	while True:
		id, text = reader.read()
		if id == register_card_id:
			log(f"Entering REGISTER mode from Card {id}")
			buzzer(buzz_on_entering_register_mode, buzz_on_entering_register_mode_speed)
			
			sleep(1.5)
			id, text = reader.read()
			data[id]=text
			save_data(data)
			
			log(f"REGISTERED Card {id} in allowed list")
			buzzer(buzz_on_registration_ok, buzz_on_registration_ok_speed)
		else:
			if id in data:
				buzzer(buzz_on_user_ok, buzz_on_user_ok_speed)
				log(f"Access GRANTED for Card {id}")
				apri_porta()
			else:
				log(f"Access DENIED for Card {id}")
				buzzer(buzz_on_user_ko, buzz_on_user_ko_speed)
		sleep(second_between_read)

except KeyboardInterrupt:
    GPIO.output(buzzer_pin, GPIO.LOW)
    GPIO.cleanup()

