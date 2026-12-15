from labscript import *
# from labscript import DigitalOut, AnalogIn
from user_devices.ADwinProII.labscript_devices_ADwin_modules import *
from user_devices.ADwinProII.labscript_devices import ADwinProII
from user_devices.ADwinProII.labscript_devices_ADwin_modules import ADwinAI8,ADwinAO8,ADwinDIO32
from user_devices.DDS_AS065.labscript_devices import DDS_AS065
from labscript_devices.IMAQdxCamera.labscript_devices import IMAQdxCamera
from user_devices.AravisCamera.labscript_devices import AravisCamera
# from user_devices.NuvuCamera.labscript_devices import NuvuCamera
from user_devices.DCAMCamera.labscript_devices import DCAMCamera
from user_devices.StaticLV2SLM.labscript_devices import StaticSLM
from user_devices.Rigol_DG4000.labscript_devices import Rigol
from user_devices.PasquansLock.labscript_devices import PasquansLock
from user_devices.RFSoC4x2.labscript_devices import RFSoC4x2, RFSoCChannel
from user_devices.Motorized_Mounts.labscript_devices import MotorizedMirrorMounts, Mirror, MirrorServo


from user_devices import unitconversions

# import routines.experiment_blocks_new as experiment

# Create ADwin-Pro II Hardware
ADwinProII("ADwin", 1, process_buffered, process_manual)
ADwinDIO32("DIO32_1", ADwin, module_address=1, TiCo=True)
ADwinDIO32("DIO32_2", ADwin, module_address=5, TiCo=True)
ADwinAO8("AO8_1", ADwin, module_address=3)
ADwinAO8("AO8_2", ADwin, module_address=4)
ADwinAI8("AI8_1", ADwin, module_address=2)
ADwinAI8("AI8_2", ADwin, module_address=6)

DDS_AS065("DDS_RF", parent_device=DIO32_1, connection="28", device_address="10.11.1.213", device_port=80, trigger_duration=0.01*ms)
#RFSoC4x2("rfsoc", parent_device=DIO32_2, connection="28", server_host="10.14.1.26", server_port=8000)
#RFSoCChannel("MW_RFSoC", parent_device=rfsoc, connection="DAC_A")

AravisCamera("MOT_Counting", parent_device=DIO32_1, connection="21", serial_number="01551991", camera_attributes={'ExposureAuto': 'Off', 'ExposureTime': mot_counting_exposure_duration_connection_table, 'GainAuto': 'Off', 'Gain': mot_counting_camera_gain, 'TriggerMode': 'On', 'TriggerActivation': 'RisingEdge', "PixelFormat": "Mono16", "Width": image_roi_width, "Height":image_roi_height, "OffsetX": image_roi_offset_x, "OffsetY": image_roi_offset_y}, orientation="PoC6", exception_on_failed_shot=False)
AravisCamera("Side_Imaging", parent_device=DIO32_2, connection="8", serial_number="0174264D", camera_attributes={'AdcBitDepth': 'Bit12', 'ExposureAuto': 'Off', 'ExposureTime': side_imaging_camera_exposure_duration, 'GainAuto': 'Off', 'Gain': side_imaging_camera_gain, 'GammaEnable': False, 'BlackLevel': 10, 'SensorShutterMode': 'GlobalReset', 'TriggerSource': 'Line0', 'TriggerActivation': 'RisingEdge', 'TriggerMode': 'On', "PixelFormat": "Mono16", "Width": side_imaging_roi_width, "Height":side_imaging_roi_height, "OffsetX": side_imaging_roi_offset_x, "OffsetY": side_imaging_roi_offset_y}, orientation="PoC2", exception_on_failed_shot=False)
# IMAQdxCamera("MOT_Counting", parent_device=DIO32_1, connection="21", serial_number="1E1001551991", camera_attributes={'AcquisitionControl::ExposureAuto': 'Off', 'AcquisitionControl::ExposureTime': mot_counting_exposure_duration_connection_table, 'AnalogControl::GainAuto': 'Off', 'AnalogControl::Gain': 0, 'AcquisitionControl::TriggerMode': 'On', 'AcquisitionControl::TriggerActivation': 'RisingEdge', "ImageFormatControl::PixelFormat": "Mono16", "ImageFormatControl::Width": image_roi_width, "ImageFormatControl::Height":image_roi_height, "ImageFormatControl::OffsetX": image_roi_offset_x, "ImageFormatControl::OffsetY": image_roi_offset_y}, orientation="PoC6", exception_on_failed_shot=False) # Install NI package manager and then NI-Vision software
# 'AcquisitionControl::FrameRateAuto': 'Off',
DCAMCamera("Orca", parent_device=DIO32_1, connection="26", serial_number="000105", pixel_size=[1.0, 1.0], camera_attributes={'READOUT SPEED': 1.0, 'TRIGGER SOURCE': 2.0, 'EXPOSURE TIME': orca_exposure_time, 'SUBARRAY HPOS': orca_record_roi_offset[0], 'SUBARRAY HSIZE': orca_record_roi_size[0], 'SUBARRAY VPOS': orca_record_roi_offset[1], 'SUBARRAY VSIZE': orca_record_roi_size[1],  'SUBARRAY MODE': 2.0})
# NuvuCamera("Nuvu", parent_device=DIO32_2, connection="14", serial_number="16593063", camera_attributes={"exposure_time":nuvu_exposure_time, "emccd_gain":nuvu_emccd_gain, "trigger_mode":1, "shutter_mode":2, "timeout": 10000}, exception_on_failed_shot=False)


StaticSLM("SLM_812", device_address='147.142.16.75', device_port=65234)

mirror_mounts = MotorizedMirrorMounts(
    name='experiment_table_mirror_mounts',
    host='10.11.1.13',    # Arduino IP address
    port=5000,
    default_mode='A',
    # Precision-mode settle time = precision_a + precision_b * |delta| (ms):
    precision_a=200,
    precision_b=2
    )

HODT_mirror = Mirror(
    name='HODT_mirror',
    parent_device=mirror_mounts,
    x_channel=5, y_channel=4,
    # x_limits=(20, 180),
    # y_limits=(30, 170),
)

# Digital Outputs
# DigitalOut("Shutter_Cooler", parent_device=DIO32_1, connection="1")
Shutter("Shutter_Cooler", parent_device=DIO32_1, connection="1", delay=(0, 0), open_state=0)
# DigitalOut("Shutter_Repump", parent_device=DIO32_1, connection="2")
Shutter("Shutter_Repump", parent_device=DIO32_1, connection="2", delay=(0, 0), open_state=0)
# DigitalOut("Shutter_2D_MOT", parent_device=DIO32_1, connection="3")
Shutter("Shutter_2D_MOT", parent_device=DIO32_1, connection="3", delay=(0, 0), open_state=0)
# DigitalOut("Shutter_Push_Beam", parent_device=DIO32_1, connection="4")
Shutter("Shutter_Push_Beam", parent_device=DIO32_1, connection="4", delay=(0, 0), open_state=0)
# DigitalOut("Shutter_MOT3", parent_device=DIO32_1, connection="5")
Shutter("Shutter_MOT3", parent_device=DIO32_1, connection="5", delay=(0, 0), open_state=0)
# DigitalOut("", parent_device=DIO32_1, connection="6")
# DigitalOut("", parent_device=DIO32_1, connection="7")
# DigitalOut("", parent_device=DIO32_1, connection="8")
DigitalOut("Switch_Coil_R2", parent_device=DIO32_1, connection="9")
DigitalOut("Switch_Coil_L1", parent_device=DIO32_1, connection="10")
DigitalOut("Switch_Coil_R1_plus_L2", parent_device=DIO32_1, connection="11")
DigitalOut("DOUT_Channel12", parent_device=DIO32_1, connection="12")
# DigitalOut("", parent_device=DIO32_1, connection="13")
# DigitalOut("", parent_device=DIO32_1, connection="14")
# DigitalOut("", parent_device=DIO32_1, connection="15")
# DigitalOut("", parent_device=DIO32_1, connection="16")
# DigitalOut("Shutter_Accordion", parent_device=DIO32_1, connection="17")
Shutter("Shutter_Accordion", parent_device=DIO32_1, connection="17", delay=(0, 0), open_state=0)
# DigitalOut("Shutter_DMD", parent_device=DIO32_1, connection="18")
Shutter("Shutter_DMD", parent_device=DIO32_1, connection="18", delay=(0, 0), open_state=0)
# DigitalOut("Shutter_808", parent_device=DIO32_1, connection="19")
Shutter("Shutter_808", parent_device=DIO32_1, connection="19", delay=(0, 0), open_state=1)
# DigitalOut("Shutter_Tweezer", parent_device=DIO32_1, connection="20")
Shutter("Shutter_Tweezer", parent_device=DIO32_1, connection="20", delay=(0, 0), open_state=1)
# Trigger("Trigger_Camera", parent_device=DIO32_1, connection="21")
# DigitalOut("Shutter_HODT", parent_device=DIO32_1, connection="22")
Shutter("Shutter_HODT", parent_device=DIO32_1, connection="22", delay=(0, 0), open_state=1)
# DigitalOut("Shutter_VODT", parent_device=DIO32_1, connection="23")
Shutter("Shutter_VODT", parent_device=DIO32_1, connection="23", delay=(0, 0), open_state=1)
# DigitalOut("Shutter_eHODT", parent_device=DIO32_1, connection="24")
Shutter("Shutter_eHODT", parent_device=DIO32_1, connection="24", delay=(0, 0), open_state=0)
# DigitalOut("Trigger_MOT_Logging", parent_device=DIO32_1, connection="25")
Trigger("Trigger_MOT_Logging", parent_device=DIO32_1, connection="25")
#DigitalOut("Trigger_Orca_Quest", parent_device=DIO32_1, connection="26")
DigitalOut("RF_Switch", parent_device=DIO32_1, connection="27")
# DigitalOut("RF_DDS_Trigger", parent_device=DIO32_1, connection="28")
DigitalOut("Trigger_Monitoring", parent_device=DIO32_1, connection="29")
# DigitalOut("Trigger_Tweezer_Modulation", parent_device=DIO32_1, connection="30")
DigitalOut("Trigger_VODT_Modulation", parent_device=DIO32_1, connection="31")
DigitalOut("Trigger_HODT_PD_Logging", parent_device=DIO32_1, connection="32")

DigitalOut("Switch_Imaging1_AOM", parent_device=DIO32_2, connection="1")
# DigitalOut("Shutter_Imaging1", parent_device=DIO32_2, connection="2")
Shutter("Shutter_Imaging1", parent_device=DIO32_2, connection="2", delay=(0, 0), open_state=1)
# DigitalOut("Shutter_Imaging2", parent_device=DIO32_2, connection="3")
Shutter("Shutter_Imaging2", parent_device=DIO32_2, connection="3", delay=(0, 0), open_state=1)
DigitalOut("Switch_Imaging2_AOM", parent_device=DIO32_2, connection="4")
# DigitalOut("Shutter_Absorption", parent_device=DIO32_2, connection="5")
Shutter("Shutter_Absorption", parent_device=DIO32_2, connection="5", delay=(0, 0), open_state=0)
# DigitalOut("", parent_device=DIO32_2, connection="6")
Shutter("Shutter_Orca_2", parent_device=DIO32_2, connection="14", delay=(0,0), open_state=0)
Shutter("Switch_Raman", parent_device=DIO32_2, connection="15", delay=(0,0), open_state=0)
Shutter("Switch_Raman_Repumper", parent_device=DIO32_2, connection="16", delay=(0,0), open_state=0)
# DigitalOut("", parent_device=DIO32_2, connection="9")
# DigitalOut("", parent_device=DIO32_2, connection="10")
# DigitalOut("", parent_device=DIO32_2, connection="11")
# DigitalOut("", parent_device=DIO32_2, connection="12")
# DigitalOut("", parent_device=DIO32_2, connection="13")
# DigitalOut("", parent_device=DIO32_2, connection="15")
# DigitalOut("", parent_device=DIO32_2, connection="16")
# DigitalOut("", parent_device=DIO32_2, connection="17")
Shutter("Shutter_Shielding", parent_device=DIO32_2, connection="17", delay=(0,0), open_state=1)
# DigitalOut("", parent_device=DIO32_2, connection="18")
# DigitalOut("", parent_device=DIO32_2, connection="19")
# DigitalOut("", parent_device=DIO32_2, connection="20")
# DigitalOut("", parent_device=DIO32_2, connection="21")
# DigitalOut("", parent_device=DIO32_2, connection="22")
# DigitalOut("", parent_device=DIO32_2, connection="23")
# DigitalOut("", parent_device=DIO32_2, connection="24")
# DigitalOut("", parent_device=DIO32_2, connection="25")
# DigitalOut("", parent_device=DIO32_2, connection="26")
# DigitalOut("", parent_device=DIO32_2, connection="27")
# DigitalOut("", parent_device=DIO32_2, connection="28")
# DigitalOut("", parent_device=DIO32_2, connection="29")
# DigitalOut("Trigger_Rigol_Microwave", parent_device=DIO32_2, connection="29")
# DigitalOut("Shutter_Nuvu", parent_device=DIO32_2, connection="31")
Shutter("Shutter_Orca_1", parent_device=DIO32_2, connection="30", delay=(0, 0), open_state=0)
DigitalOut("Switch_Microwave", parent_device=DIO32_2, connection="31")

# Analog Outputs
ADwinAnalogOut("VCO_Repump", parent_device=AO8_1, connection="1")
ADwinAnalogOut("Mixer_Cooler", parent_device=AO8_1, connection="2")
ADwinAnalogOut("Mixer_Repump", parent_device=AO8_1, connection="3")
ADwinAnalogOut("VCO_Cooler", parent_device=AO8_1, connection="4")
ADwinAnalogOut("Mixer_eHODT", parent_device=AO8_1, connection="5")
ADwinAnalogOut("Mixer_808_Shielding", parent_device=AO8_1, connection="6")
ADwinAnalogOut("AOUT_7", parent_device=AO8_1, connection="7")
ADwinAnalogOut("Mixer_808_Tweezer", parent_device=AO8_1, connection="8")

ADwinAnalogOut("Coil_R1_plus_L2", parent_device=AO8_2, connection="1", unit_conversion_class=unitconversions.OffsetField)
ADwinAnalogOut("Coil_L1", parent_device=AO8_2, connection="2", limits=(0,10))
ADwinAnalogOut("Coil_R2", parent_device=AO8_2, connection="3", limits=(0,10))
ADwinAnalogOut("Mixer_HODT", parent_device=AO8_2, connection="4")
ADwinAnalogOut("Mixer_VODT", parent_device=AO8_2, connection="5")
ADwinAnalogOut("Mixer_Tweezer", parent_device=AO8_2, connection="6")
ADwinAnalogOut("Mixer_Raman", parent_device=AO8_2, connection="7")
ADwinAnalogOut("Mixer_Raman_Repumper", parent_device=AO8_2, connection="8")

# Analog Inputs
AnalogIn("Photodiode_Raman_Repumper", parent_device=AI8_1, connection="1")
AnalogIn("Photodiode_VODT", parent_device=AI8_1, connection="2", scale_factor=8)
AnalogIn("Photodiode_Tweezer_Gain1", parent_device=AI8_1, connection="3")
AnalogIn("Photodiode_HODT", parent_device=AI8_1, connection="4")
AnalogIn("Photodiode_Tweezer_Gain50", parent_device=AI8_1, connection="5")
AnalogIn("LEM_Coil_R2", parent_device=AI8_1, connection="6")
AnalogIn("LEM_Coil_L1", parent_device=AI8_1, connection="7")
AnalogIn("LEM_Coil_R1_plus_L2", parent_device=AI8_1, connection="8")

AnalogIn("Photodiode_808_Tweezer_Before_SLM_Gain1", parent_device=AI8_2, connection="1")
AnalogIn("Photodiode_MOT1_Gain1", parent_device=AI8_2, connection="2")
AnalogIn("Photodiode_MOT3", parent_device=AI8_2, connection="3")
AnalogIn("Photodiode_eHODT", parent_device=AI8_2, connection="4")
AnalogIn("Photodiode_Shielding", parent_device=AI8_2, connection="5")
AnalogIn("Photodiode_Flashing", parent_device=AI8_2, connection="6", scale_factor=4)
AnalogIn("Photodiode_808_Tweezer_Gain1", parent_device=AI8_2, connection="7")
AnalogIn("Photodiode_808_Tweezer_Gain50", parent_device=AI8_2, connection="8")
#AnalogIn("AIN_16", parent_device=AI8_2, connection="8", scale_factor=8)

Rigol("Trap_Modulation_Rigol", parent_device=DIO32_1, connection={2: "30"}, device_address="10.14.1.9")
Rigol("Raman_Pulse_Rigol", parent_device=DIO32_2, connection={1: "29", 2: "27"}, device_address="10.14.1.12")
Rigol("Flashing_Rigol", parent_device=DIO32_2, connection={1: "6", 2: "7"}, device_address="uc-hqa-rigol-07", trigger_duration=1*us)
Rigol("Flashing_AOM_Rigol", parent_device=None, connection=None, device_address='uc-hqa-rigol-08')

PasquansLock("Imaging1_Lock", host='uc-hqa-raspberry-07', port=8000, parent_device=None, connection=None)
PasquansLock("Imaging2_Lock", host='10.11.1.207', port=8000, parent_device=None, connection=None)

import routines.experiment_blocks as experiment
import routines.shielding_measurement as shielding_measurement

class Experiment_Parameters:
    def __init__(self):
        self.offset_field = 0
        self.gradient_field_coil_l1 = 0
        self.gradient_field_coil_r2 = 0
        
        self.tweezer_812_power = 0
        self.tweezer_812_pd_after_slm_gain1_unit_conversion = unitconversions.Photodiode(parameters={"offset": tweezer_812_pd_after_slm_gain1_offset, "slope": tweezer_812_pd_after_slm_gain1_slope})
        self.tweezer_812_pd_after_slm_gain50_unit_conversion = unitconversions.Photodiode(parameters={"offset": tweezer_812_pd_after_slm_gain50_offset, "slope": tweezer_812_pd_after_slm_gain50_slope})
        self.tweezer_812_pd_before_slm_gain1_unit_conversion = unitconversions.Photodiode(parameters={"offset": tweezer_812_pd_before_slm_gain1_offset, "slope": tweezer_812_pd_before_slm_gain1_slope})
        
        self.hodt_power = 0
        self.hodt_pd_gain1_unit_conversion = unitconversions.Photodiode(parameters={"offset": hodt_pd_gain1_offset, "slope": hodt_pd_gain1_slope})
        
        self.vodt_power = 0
        self.vodt_pd_gain1_unit_conversion = unitconversions.Photodiode(parameters={"offset": vodt_pd_gain1_offset, "slope": vodt_pd_gain1_slope})
        self.vodt_pd_gain50_unit_conversion = unitconversions.Photodiode(parameters={"offset": vodt_pd_gain50_offset, "slope": vodt_pd_gain50_slope})
        
        self.tweezer_power = 0
        self.tweezer_pd_gain1_unit_conversion = unitconversions.Photodiode(parameters={"offset": tweezer_pd_gain1_offset, "slope": tweezer_pd_gain1_slope})
        self.tweezer_pd_gain50_unit_conversion = unitconversions.Photodiode(parameters={"offset": tweezer_pd_gain50_offset, "slope": tweezer_pd_gain50_slope})

        self.rf_amplitude_conversion = unitconversions.RFAmplitude()


if __name__ == '__main__':
    # devices = devices.Devices()
    # hqa = experiment.Experiment(devices)
    
    parameters = Experiment_Parameters()

    start() 

    t = 0 * ms

    add_time_marker(t, "Initialize Experiment")
    t = experiment.initialize(t, parameters)

    add_time_marker(t, "Start MOT Loading")
    t = experiment.mot_loading(t, parameters)

    if use_mot_compression:

        add_time_marker(t, "Start MOT Compression")
        t = experiment.mot_compression(t, parameters)
        # Side_Imaging.expose(t - side_imaging_camera_delay-5*ms, trigger_duration = 5*us, name = 'Side_Image')
        # MOT_Counting.expose(t - mot_camera_delay - 5*ms, trigger_duration = 5*ms, name = 'MOT_Counting')

    if use_hodt or use_vodt or use_tweezer:
        add_time_marker(t, "Start MOT Release")
        t = experiment.mot_release(t, parameters)


    t_hodt = t_vodt = t_tweezer = t_tweezer_812 = t
    if use_hodt or use_vodt or use_tweezer or use_tweezer_812:
        add_time_marker(t, "Start ODT")
        t_odt_prep = experiment.odt_prep(t, parameters)
        # if use_dark_spot_odt:
        #     t = experiment.dark_spot_odt(t, parameters)
        if use_hodt:
            t = experiment.hodt(t, parameters, t_odt_prep)
        if use_vodt:
            t = experiment.vodt(t, parameters)
        if use_tweezer:
            t = experiment.tweezer(t, parameters)
        if use_tweezer_812:
            t = experiment.tweezer_812(t, parameters)

        t = max(t, t_odt_prep) + 1*us
    

    if do_tweezer_spilling:
        add_time_marker(t, "Spilling")
        
        for i in range(spilling_repetitions):
            t = experiment.spilling(t, parameters)
        
    if do_tweezer_spilling_812:
        add_time_marker(t, "Spilling 812")
        for i in range(spilling_812_repetitions):
            t = experiment.spilling_812(t, parameters)

    if do_tweezer_812_modulation:
        add_time_marker(t, "Tweezer 812 Modulation")
        t = experiment.tweezer_812_modulation(t, parameters)
        t = experiment.spilling_812(t, parameters)

    if do_flashing:
        t += flashing_delay

    if do_tweezer_shielding_fidelity_measurement:
        add_time_marker(t, "Tweezer Shielding Fidelity Measurement")
        t = shielding_measurement.tweezer_shielding_fidelity_measurement(t, parameters)

    if do_microwave_pulse:
        add_time_marker(t, "Start Microwave Pulse")
        experiment.microwave(t, parameters)

    if do_raman_pulse:
        add_time_marker(t, "Start Raman Pulse")
        raman_end_time = experiment.raman(t, parameters)
        if raman_start_tof_after_raman:
            t = raman_end_time



    if flashing_turn_off_traps:
        Shutter_HODT.close(t)
        Mixer_HODT.set_PID(t, None)
        Mixer_HODT.constant(t-1*us, 0)
        Mixer_HODT.constant(t + shutter_delay, hodt_power_heating)
        
        Shutter_VODT.close(t)
        Mixer_VODT.set_PID(t, None, set_output=0)
        Mixer_VODT.constant(t + shutter_delay, vodt_power_heating)
        
        Shutter_Tweezer.close(t)
        Mixer_Tweezer.set_PID(t, None, set_output=0)
        Mixer_Tweezer.constant(t + shutter_delay, tweezer_power_heating)
        
        Shutter_808.close(t+10*ms)
        Mixer_808_Tweezer.set_PID(t, None, set_output=0)
        Mixer_808_Tweezer.constant(t + shutter_delay, tweezer_812_power_heating)
        
        Shutter_Shielding.close(t)
        Mixer_808_Shielding.set_PID(t, None)
        Mixer_808_Shielding.constant(t + shutter_delay, 4)

        

        
    if do_flashing:
        t += flashing_time_of_flight
        add_time_marker(t, "Start Flashing")
        t = experiment.flashing(t, parameters)

    if do_scattering_rate_measurement:
        add_time_marker(t, "Scattering rate measurement")
        t = experiment.measure_scattering_rate(t, parameters)
        
    if measure_tweezer_trap_frequencies:
        ######################################################################################
        ### - Prepare atoms in the 1064 tweezer
        ### - Disable Spilling
        ###   - Set spilling depth to desired atom number
        ### - Enable Tweezer Modulation
        ### - Enable Counting in the MOT
        ######################################################################################
        add_time_marker(t, "Start Tweezer Trap Frequency Measurement")
        t = experiment.spilling(t, parameters)
        
        t = experiment.tweezer_modulation(t, parameters)
        
        t = experiment.spilling(t, parameters)
        
    if do_shielding_measurement:
        #######################################################################################
        ### - Prepare atoms in the 812 tweezer
        ### - Disable Spilling
        ### - Set parameters in the "Shielding Measurement" block
        #######################################################################################
        t = experiment.spilling_812(t, parameters)
        
        if parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.mW_to_base(tweezer_812_shielding_power) < tweezer_812_pd_after_slm_gain50_upper_limit:
            # Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Before_SLM_Gain1, set_output="last")
            Mixer_808_Tweezer.ramp(t,
                                tweezer_812_ramp_duration,
                                parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(parameters.tweezer_812_power),
                                parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.mW_to_base(tweezer_812_shielding_power),
                                adwin_ramp_sampling_rate)
            parameters.tweezer_812_power = tweezer_812_shielding_power
        else:
            Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain1, set_output="last")
            Mixer_808_Tweezer.ramp(t,
                                tweezer_812_ramp_duration,
                                parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(parameters.tweezer_812_power),
                                parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.mW_to_base(tweezer_812_shielding_power),
                                adwin_ramp_sampling_rate)
            parameters.tweezer_812_power = tweezer_812_shielding_power
        
        
        
        t += tweezer_812_ramp_duration
        
        t += tweezer_812_hold_duration
        
        # t += flashing_delay
        
        # t = experiment.flashing(t, parameters)
        
        # t += flashing_delay
        
        if parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.mW_to_base(tweezer_812_shielding_power) < tweezer_812_pd_after_slm_gain50_upper_limit:
            Mixer_808_Tweezer.ramp(t,
                                tweezer_812_ramp_duration,
                                parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.mW_to_base(parameters.tweezer_812_power),
                                parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(tweezer_812_evap_end_power),
                                adwin_ramp_sampling_rate)
            parameters.tweezer_812_power = tweezer_812_evap_end_power
            t += tweezer_812_ramp_duration
        else:
            Mixer_808_Tweezer.ramp(t,
                                tweezer_812_ramp_duration,
                                parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.mW_to_base(parameters.tweezer_812_power),
                                parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(tweezer_812_evap_end_power),
                                adwin_ramp_sampling_rate)
            parameters.tweezer_812_power = tweezer_812_evap_end_power
            t += tweezer_812_ramp_duration
            Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain50, set_output=0.18)
            Mixer_808_Tweezer.constant(t, parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(parameters.tweezer_812_power))
        
        t = experiment.spilling_812(t, parameters)
    


    if take_mot_image:
        add_time_marker(t, "Start MOT Image")
        MOT_Counting.expose(t + imag_odt_start, trigger_duration = 5*ms, name = 'MOT_Counting')
        t += 200 * ms

    if take_cmot_image:
        if use_mot_compression and use_hodt:
            t += mot_recapture_delay
            add_time_marker(t, "Start MOT Recapture")
            t = experiment.mot_recapture(t, parameters)
        add_time_marker(t, "Start MOT Image")
        t = experiment.odt_imaging(t, parameters)

    add_time_marker(t, "Reset")
    t = experiment.reset(t, parameters)

    if take_magnetic_field_traces:
        LEM_Coil_R2.acquire('LEM_Coil_R2', 10*ms, t)
        LEM_Coil_L1.acquire('LEM_Coil_L1', 10*ms, t)
        LEM_Coil_R1_plus_L2.acquire('LEM_Coil_R1_plus_L2', 10*ms, t)

    if take_photodiode_traces:
        # Photodiode_MOT2.acquire('Photodiode_MOT2', 10*ms, t)
        Photodiode_VODT.acquire('Photodiode_VODT', 10*ms, t)
        # Photodiode_Tweezer_Gain1.acquire('Photodiode_Tweezer_Gain1', 10*ms, t)
        # Photodiode_HODT.acquire('Photodiode_HODT', 10*ms, t)
        Photodiode_Tweezer_Gain1.acquire('Photodiode_Tweezer_Gain1', 10*ms, t)
        Photodiode_Tweezer_Gain50.acquire('Photodiode_Tweezer_Gain50', 10*ms, t)
        Photodiode_MOT1_Gain1.acquire('Photodiode_MOT1_Gain1', 10*ms, t)
        #Photodiode_MOT3.acquire('Photodiode_MOT3', 10*ms, t)
        # Photodiode_eHODT.acquire('Photodiode_eHODT', 10*ms, t)
        # Photodiode_Shielding.acquire('Photodiode_Shielding', 10*ms, t)
        Photodiode_HODT.acquire('Photodiode_HODT', 10*ms, t)

        if do_raman_pulse:
            Photodiode_Raman.acquire('Photodiode_Raman', 10*ms, t)
            Photodiode_Raman_Repumper.acquire('Photodiode_Raman_Repumper', 10*ms, t)
    
        if use_tweezer_812:
            Photodiode_808_Tweezer_Gain1.acquire('Photodiode_808_Tweezer_Gain1', 10*ms, t)
            Photodiode_808_Tweezer_Before_SLM_Gain1.acquire('Photodiode_808_Tweezer_Before_SLM_Gain1', 10*ms, t)
            Photodiode_808_Tweezer_Gain50.acquire('Photodiode_808_Tweezer_Gain50', 10*ms, t)
            Photodiode_Shielding.acquire('Photodiode_Shielding', 10*ms, t)

    stop(t + 100 * us, target_cycle_time=experiment_cycle_time, cycle_time_delay_after_programming=False)
