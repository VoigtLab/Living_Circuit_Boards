## Time-series imager code for Doosthosseini H. et al. (2025)
## Author: Haorong Chen, Hamid Doosthosseini

global min_green_exposure
global min_white_exposure
global time_margin 
time_init_wait = 19/60 #6 # in hours
time_step = 30  # in minutes
min_green_exposure = 2 # 10 # in seconds
min_white_exposure = .2  # 
time_margin = 4  # 2 # in seconds
global arduino
global camera
global dir_name
# modules
import time
import datetime
from send2trash import send2trash
import serial  # you need to install the pySerial :pyserial.sourceforge.net
import serial.tools.list_ports
import camera_lib
import zwoasi as asi
import os

# functions
def time_name(prefix):
    timestamp = str(datetime.datetime.now()).replace(':', '_')
    timestamp = timestamp.split('.')[0]
    return prefix + '_' + timestamp + '.tiff'

 
def take_one_image(color, fold):
    global min_green_exposure
    global min_white_exposure
    global camera
    global time_margin
    global dir_name
    if color == 'green' or color == 'dark':
        min_exposure = min_green_exposure
    elif color == 'white':
        min_exposure = min_white_exposure
    else:
        print('unrecognized color')
    camera.set_control_value(asi.ASI_EXPOSURE, int(1000000*min_exposure*fold))  # in micro second
    if color == 'green':
        filename = os.path.join(dir_name, time_name(str(fold)+'x'))
    else:
        filename = os.path.join(dir_name, time_name(color+' '+str(fold)+'x'))
    camera.capture(filename = filename)
    camera_lib.save_control_values(filename, camera.get_control_values())
    time.sleep(time_margin)
    # time.sleep(min_exposure*fold + time_margin)

def take_images():
    global arduino
    global time_margin
    # take dark exposure
    # arduino.write(b'N')  
    # time.sleep(time_margin)
    # take_one_image('dark', 4)
    # green light on
    arduino.write(b'G')  
    time.sleep(time_margin)
    # take bracket exposure
    take_one_image('green', 1)
    take_one_image('green', 2)
    take_one_image('green', 4)
    # green light off, white light on
    arduino.write(b'W')  
    time.sleep(time_margin)
    # take white image
    take_one_image('white', 1)
     # turn both light off
    arduino.write(b'N')  
    # take dark exposure again


#----------------------- main starts
# -- define a folder for all the data images
print('remember to load arduino LEDlistener2')
dir_name = input('folder name to store image sequence:\n')
dir_name = os.path.join(r'C:\image_data', dir_name)
if not os.path.exists(dir_name):
    os.makedirs(dir_name)
# -- connect arduino
ports = list(serial.tools.list_ports.comports())
for p in ports:
    print(p)
    if "Arduino" in p.description:
        print("This is an Arduino!")
        break
arduino = serial.Serial(p.device, 9600)
time.sleep(time_margin*2)
# -- connect camera
camera = camera_lib.init_camera()

# take test sample image
print('taking test picture')
arduino.write(b'G')  
time.sleep(time_margin)
take_one_image('green', 1)

arduino.write(b'W')  
time.sleep(time_margin)
take_one_image('white', 1)

arduino.write(b'N')  
print('done taking test picture')
temp_time = time.time() + time_init_wait*3600
print('imaging sequence starts at about '\
        + str(datetime.datetime.fromtimestamp(temp_time)))
time.sleep(time_init_wait*3600)

# -- start imaging sequence
very_start_time = time.time()
i = 0
stop_dir = os.path.join(dir_name, 'stop')
while(True):
    if os.path.exists(stop_dir):
        send2trash(stop_dir)
        print('Stop flag detected')
        break
    start_time = very_start_time + i*time_step*60
    next_time = start_time + time_step*60
    i += 1
    print('Start imaging at ' + str(datetime.datetime.fromtimestamp(start_time)))
    take_images()
    print('\t Done imaging. Next imaging starts at ' \
        + str(datetime.datetime.fromtimestamp(next_time)))
    end_time = time.time()
    time_wait = next_time - end_time
    time.sleep(time_wait)
