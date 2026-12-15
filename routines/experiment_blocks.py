from labscript import *
import builtins


def quadratic_ramp(t_rel, duration, initial, final):
    return final + (initial - final) * ((t_rel / duration)-1) ** 2

def exponential_ramp(t_rel, duration, initial, final, tau):
    if initial == 0:
        initial = 1e-9  # Avoid division by zero
    return final + (initial - final) * np.exp(-t_rel / tau)

def quintic_smoothstep(t_rel, duration, initial, final):
    x = np.clip(t_rel / duration, 0, 1)
    smooth = 6*x**5 - 15*x**4 + 10*x**3
    return initial + (final - initial) * smooth

def initialize(t, parameters):

    Imaging1_Lock.fixed_frequency(frequency_hz=flashing_lock1_frequency)
    Imaging2_Lock.fixed_frequency(frequency_hz=flashing_lock2_frequency)
    
    initialize_time = 10*ms
    
    ####################
    # Digital Outputs
    ####################
    
    # Shutters
    Shutter_Cooler.open(t)
    Shutter_Repump.open(t)
    Shutter_2D_MOT.open(t)
    Shutter_Absorption.go_low(t)
    Shutter_808.go_low(t)
    Shutter_DMD.go_high(t)
    Shutter_Accordion.go_high(t)
    Shutter_MOT3.open(t)
    Shutter_Orca_1.close(t)
    Shutter_Orca_2.close(t)
    #Shutter_Raman.close(t)
    
    Shutter_Push_Beam.close(t)
    
    # AOMs
    Switch_Imaging1_AOM.go_high(t)
    Switch_Imaging2_AOM.go_high(t)
    
    # Magnetic Field Switches
    Switch_Coil_R2.go_high(t)
    Switch_Coil_L1.go_high(t)
    Switch_Coil_R1_plus_L2.go_high(t)
    
    DOUT_Channel12.go_high(t)
    
    ###################
    # Analog Outputs
    ###################
    
    # =========================================================================
    # Initialize PID parameters (once at start of shot)
    # =========================================================================
    
    # Magnetic Coils - use LEM current sensors as feedback
    Coil_R1_plus_L2.init_PID(LEM_Coil_R1_plus_L2, P=pid_coil23_p, I=pid_coil23_i, D=pid_coil23_d)
    Coil_L1.init_PID(LEM_Coil_L1, P=pid_coil1_p, I=pid_coil1_i, D=pid_coil1_d)
    Coil_R2.init_PID(LEM_Coil_R2, P=pid_coil4_p, I=pid_coil4_i, D=pid_coil4_d)
    
    # Optical Dipole Traps - use photodiodes as feedback
    Mixer_HODT.init_PID(Photodiode_HODT, P=pid_hodt_p, I=pid_hodt_i, D=pid_hodt_d)
    Mixer_VODT.init_PID(Photodiode_VODT, P=pid_vodt_p, I=pid_vodt_i, D=pid_vodt_d)
    Mixer_eHODT.init_PID(Photodiode_eHODT, P=pid_ehodt_p, I=pid_ehodt_i, D=pid_ehodt_d)
    
    # Tweezer - two different gain photodiodes for different power ranges
    Mixer_Tweezer.init_PID(Photodiode_Tweezer_Gain50, P=pid_tweezer_p, I=pid_tweezer_i, D=pid_tweezer_d)
    Mixer_Tweezer.init_PID(Photodiode_Tweezer_Gain1, P=pid_tweezer_gain1_p, I=pid_tweezer_gain1_i, D=pid_tweezer_gain1_d)
    # Alternative: Mixer_Tweezer.init_PID(Photodiode_Tweezer_Gain1, P=pid_tweezer_low_p, I=pid_tweezer_low_i, D=pid_tweezer_low_d)
    
    # 808nm Tweezer
    Mixer_808_Tweezer.init_PID(Photodiode_808_Tweezer_Gain1, P=pid_808_p, I=pid_808_i, D=pid_808_d)
    Mixer_808_Tweezer.init_PID(Photodiode_808_Tweezer_Before_SLM_Gain1, P=pid_808_before_slm_p, I=pid_808_before_slm_i, D=pid_808_before_slm_d)
    Mixer_808_Tweezer.init_PID(Photodiode_808_Tweezer_Gain50, P=pid_808_gain50_p, I=pid_808_gain50_i, D=pid_808_gain50_d)
    
    Mixer_808_Shielding.init_PID(Photodiode_Shielding, P=pid_shielding_808_p, I=pid_shielding_808_i, D=pid_shielding_808_d)

    # Mixer_Raman.init_PID(Photodiode_Raman, P=pid_raman_p, I=pid_raman_i, D=pid_raman_d)
    # Mixer_Raman_Repumper.init_PID(Photodiode_Raman_Repumper, P=pid_raman_repump_p, I=pid_raman_repump_i, D=pid_raman_repump_d)
    
    # =========================================================================
    # Activate PIDs at time t=0
    # =========================================================================
    
    # Activate Coil PIDs
    Coil_R1_plus_L2.set_PID(t, LEM_Coil_R1_plus_L2, set_output=0)
    Coil_L1.set_PID(t, LEM_Coil_L1, set_output=0)
    Coil_R2.set_PID(t, LEM_Coil_R2, set_output=0)
    
    # Analog Channels
    VCO_Repump.constant(t, vco_repump)
    Mixer_Repump.constant(t, power_repump_load)
    VCO_Cooler.constant(t, vco_cooler)
    Mixer_Cooler.constant(t, 0.39)
    Mixer_808_Tweezer.constant(t, tweezer_812_power_heating)
    Coil_R1_plus_L2.constant(t, 0)
    Coil_L1.ramp(t, initialize_time, 0, coil_load_l1_gradient, adwin_ramp_sampling_rate)
    Coil_R2.ramp(t, initialize_time, 0, coil_load_r2_gradient, adwin_ramp_sampling_rate)
    Mixer_HODT.constant(t, hodt_power_heating)
    
    # =========================================================================
    # Setup SLM
    # =========================================================================
    if use_tweezer_812:
        for coefficient_name in slm_coefficients:
            SLM_812.set_coefficient(coefficient_name, builtins.__dict__[coefficient_name])
    
    t += initialize_time
    
    return t

def mot_loading(t, parameters):
    VCO_Repump.constant(t, vco_repump)
    VCO_Cooler.constant(t, vco_cooler)
    Mixer_Cooler.constant(t, power_cooler_load)
    Mixer_Repump.constant(t, power_repump_load)
    Coil_L1.constant(t, coil_load_l1_gradient*shutoff)
    Coil_R2.constant(t, coil_load_r2_gradient*shutoff)
    parameters.gradient_field_coil_l1 = coil_load_l1_gradient*shutoff
    parameters.gradient_field_coil_r2 = coil_load_r2_gradient*shutoff
    Shutter_Push_Beam.open(t)
    
    Trigger_MOT_Logging.trigger(t+10*ms, trigger_duration)
    
    t += mot_loading_duration
    
    Shutter_Push_Beam.close(t)
    Shutter_2D_MOT.close(t)
    
    return t

def mot_release(t, parameters):
    # Shutter_2D_MOT.close(t)
    
    Mixer_Cooler.constant(t, 0)
    Mixer_Repump.constant(t, 0)
    
    Coil_L1.set_PID(t, None)
    Coil_R2.set_PID(t, None)
    Coil_L1.constant(t, 0)
    Coil_R2.constant(t, 0)
    parameters.gradient_field_coil_l1 = 0
    parameters.gradient_field_coil_r2 = 0
    
    return t

def mot_compression(t, parameters):

    Mixer_Repump.ramp(t, compression_ramp_duration, compression_repump_initial_power, compression_repump_end_power, adwin_ramp_sampling_rate)
    VCO_Repump.ramp(t, compression_ramp_duration, compression_repump_initial_frequency, compression_repump_end_frequency, adwin_ramp_sampling_rate)

    Mixer_Cooler.ramp(t, compression_ramp_duration, compression_cooler_initial_power, compression_cooler_end_power, adwin_ramp_sampling_rate)
    VCO_Cooler.ramp(t, compression_ramp_duration, compression_cooler_initial_frequency, compression_cooler_end_frequency, adwin_ramp_sampling_rate)

    Coil_L1.ramp(t, compression_ramp_duration, compression_coil1_initial, compression_coil1_end, adwin_ramp_sampling_rate)
    Coil_R2.ramp(t, compression_ramp_duration, compression_coil4_initial, compression_coil4_end, adwin_ramp_sampling_rate)
    parameters.gradient_field_coil_l1 = compression_coil1_end
    parameters.gradient_field_coil_r2 = compression_coil4_end

    t += compression_ramp_duration

    Mixer_Repump.constant(t, 0)
    
    t += compression_cooler_hold_duration

    Mixer_Cooler.constant(t, 0) # Changed this from Repumper to Cooler
    
    # Mixer_Repump.constant(t, comp_repump_power_start)
    # Mixer_Cooler.constant(t, comp_cooler_power_start)
    # VCO_Repump.ramp(t+comp_freq_start, comp_freq_duration, comp_repump_freq_start, comp_repump_freq_end, adwin_ramp_sampling_rate)
    # VCO_Cooler.ramp(t+comp_freq_start, comp_freq_duration, comp_cooler_freq_start, comp_cooler_freq_end, adwin_ramp_sampling_rate)
    # Mixer_Repump.ramp(t+comp_power_start, comp_power_duration, comp_repump_power_start, comp_repump_power_end, adwin_ramp_sampling_rate)
    # Mixer_Cooler.ramp(t+comp_power_start, comp_power_duration, comp_cooler_power_start, comp_cooler_power_end, adwin_ramp_sampling_rate)
    
    # Coil_R1_plus_L2.ramp(t+comp_coil_start, comp_coil_duration, comp_coil23_start, comp_coil23_end, adwin_ramp_sampling_rate, units='G')
    # parameters.offset_field = comp_coil23_end
    # Coil_L1.ramp(t+comp_coil_start, comp_coil_duration, comp_coil1_start, comp_coil1_end, adwin_ramp_sampling_rate)
    # Coil_R2.ramp(t+comp_coil_start, comp_coil_duration, comp_coil4_start, comp_coil4_end, adwin_ramp_sampling_rate)
    
    # t += np.max([comp_freq_start+comp_freq_duration, comp_power_start+comp_power_duration, comp_coil_start+comp_coil_duration])
    
    return t

def mot_recapture(t, parameters):
    
    if use_hodt or use_vodt or use_tweezer or use_tweezer_812:
        Switch_Coil_R1_plus_L2.go_low(t)
        Coil_R1_plus_L2.set_PID(t, None)
        Coil_R1_plus_L2.constant(t, 0)
        parameters.offset_field = 0
        Switch_Coil_R2.go_low(t)
        Switch_Coil_L1.go_low(t)
    
    Shutter_HODT.go_low(t)
    Mixer_HODT.set_PID(t, None)
    Mixer_HODT.constant(t, 0)
    Mixer_HODT.constant(t + shutter_delay, hodt_power_heating)
    
    Shutter_VODT.go_low(t)
    Mixer_VODT.set_PID(t, None, set_output=0)
    Mixer_VODT.constant(t + shutter_delay, vodt_power_heating)
    
    Shutter_Tweezer.go_low(t)
    Mixer_Tweezer.set_PID(t, None, set_output=0)
    Mixer_Tweezer.constant(t + shutter_delay, tweezer_power_heating)
    
    Shutter_808.close(t)
    Mixer_808_Tweezer.set_PID(t, None, set_output=0)
    Mixer_808_Tweezer.constant(t + shutter_delay, tweezer_812_power_heating)
    
    Shutter_Shielding.close(t)
    Mixer_808_Shielding.set_PID(t, None)
    Mixer_808_Shielding.constant(t + shutter_delay, 4)
    
    
    t += mot_recapture_time_of_flight
    
    Switch_Coil_R2.go_high(t)
    Switch_Coil_L1.go_high(t)
    
    Coil_L1.set_PID(t, LEM_Coil_L1, set_output=0)
    Coil_R2.set_PID(t, LEM_Coil_R2, set_output=0)
    
    Coil_L1.ramp(t,
                 recapture_coil_ramp_duration,
                 0,
                 recapture_coil_l1,
                 adwin_ramp_sampling_rate)
    Coil_R2.ramp(t,
                recapture_coil_ramp_duration,
                0,
                recapture_coil_r2,
                adwin_ramp_sampling_rate)
    parameters.gradient_field_coil_l1 = recapture_coil_l1
    parameters.gradient_field_coil_r2 = recapture_coil_r2
    
    t += recapture_mot_light_delay
    
    Mixer_Cooler.constant(t - 2*shutter_delay, 0)
    Mixer_Repump.constant(t - 2*shutter_delay, 0)
    Shutter_Cooler.open(t - shutter_delay)
    Shutter_Repump.open(t - shutter_delay)
    VCO_Repump.constant(t, vco_repump)
    VCO_Cooler.constant(t, vco_cooler)
    Mixer_Cooler.ramp(t,
                       recapture_coil_ramp_duration,
                       0,
                       power_cooler_load,
                       adwin_ramp_sampling_rate)
    # Mixer_Cooler.constant(t, power_cooler_load)
    Mixer_Repump.ramp(t,
                    recapture_coil_ramp_duration,
                    0,
                    power_repump_load,
                    adwin_ramp_sampling_rate)
    # Mixer_Repump.constant(t, power_repump_load)
    
    t += recapture_coil_ramp_duration + mot_recapture_hold_duration
    
    Coil_L1.ramp(t,
                    recapture_recompression_duration,
                    recapture_coil_l1,
                    imag_odt_coil1,
                    adwin_ramp_sampling_rate)
    Coil_R2.ramp(t,
                    recapture_recompression_duration,
                    recapture_coil_r2,
                    imag_odt_coil4,
                    adwin_ramp_sampling_rate)
    parameters.gradient_field_coil_l1 = imag_odt_coil1
    parameters.gradient_field_coil_r2 = imag_odt_coil4
    
    t += recapture_mot_light_delay
    
    VCO_Repump.ramp(t,
                    recapture_recompression_duration,
                    vco_repump,
                    imag_odt_vco_repump,
                    adwin_ramp_sampling_rate)
    VCO_Cooler.ramp(t,
                    recapture_recompression_duration,
                    vco_cooler,
                    imag_odt_vco_cooler,
                    adwin_ramp_sampling_rate)
    Mixer_Cooler.ramp(t,
                    recapture_recompression_duration,
                    power_cooler_load,
                    imag_odt_power_cooler,
                    adwin_ramp_sampling_rate)
    Mixer_Repump.ramp(t,
                    recapture_recompression_duration,
                    power_repump_load,
                    imag_odt_power_repump,
                    adwin_ramp_sampling_rate)
    
    t += recapture_recompression_duration
    
    return t
    
    
    
    
    
    
    
    

def release_recapture_2(t, parameters):
    
    # ===================
    # Digital Events
    # ===================
    
    # Switch_Coil_R2.go_low(t + recapture_coil_switch - 5*ms)
    Switch_Coil_R2.go_high(t + recapture_coil_switch + 5*ms)
    
    # Switch_Coil_L1.go_low(t + recapture_coil_switch - 5*ms)
    Switch_Coil_L1.go_high(t + recapture_coil_switch + 5*ms)
    
    Switch_Coil_R1_plus_L2.go_low(t + recapture_coil_switch)
    DOUT_Channel12.go_low(t + recapture_coil_switch)
    
    # Coil_R1_plus_L2.ramp(t + recapture_coil_switch - 10*ms,
    #                      10*ms,
    #                      parameters.offset_field,
    #                      0,
    #                      adwin_ramp_sampling_rate, units='G')
    Coil_R1_plus_L2.set_PID(t + recapture_coil_switch, None)
    Coil_R1_plus_L2.constant(t + recapture_coil_switch, 0)
    parameters.offset_field = 0
    
    Shutter_Cooler.go_low(t - shutter_delay)
    Shutter_Repump.go_low(t - shutter_delay)
    
    Shutter_HODT.go_low(t)
    Mixer_HODT.set_PID(t, None)
    Mixer_HODT.constant(t, 0)
    Mixer_HODT.constant(t + shutter_delay, hodt_power_heating)
    
    Shutter_VODT.go_low(t)
    Mixer_VODT.set_PID(t, None, set_output=0)
    Mixer_VODT.constant(t + shutter_delay, vodt_power_heating)
    
    Shutter_Tweezer.go_low(t)
    Mixer_Tweezer.set_PID(t, None, set_output=0)
    Mixer_Tweezer.constant(t + shutter_delay, tweezer_power_heating)
    
    Shutter_808.close(t)
    Mixer_808_Tweezer.set_PID(t, None, set_output=0)
    Mixer_808_Tweezer.constant(t + shutter_delay, tweezer_812_power_heating)
    
    Shutter_Shielding.close(t)
    Mixer_808_Shielding.set_PID(t, None)
    Mixer_808_Shielding.constant(t + shutter_delay, 4)

    # ===================
    # Analog Events
    # ===================
    
    VCO_Repump.constant(t + recapture_release_time, vco_repump)
    VCO_Repump.ramp(t + recapture_hold + recapture_release_time, 
                    recapture_recomp_time, 
                    vco_repump, 
                    imag_odt_vco_repump, 
                    adwin_ramp_sampling_rate)
    
    Mixer_Cooler.constant(t + recapture_release_time - aom_on_delay, 0)
    Mixer_Cooler.constant(t + recapture_release_time, power_cooler_load)
    Mixer_Cooler.ramp(t + recapture_hold + recapture_release_time,
                      recapture_recomp_time,
                      power_cooler_load,
                      imag_odt_power_cooler,
                      adwin_ramp_sampling_rate)
    
    Mixer_Repump.constant(t + recapture_release_time - aom_on_delay, 0)
    Mixer_Repump.constant(t + recapture_release_time, power_repump_load)
    Mixer_Repump.ramp(t + recapture_hold + recapture_release_time,
                      recapture_recomp_time,
                      power_repump_load,
                      imag_odt_power_repump,
                      adwin_ramp_sampling_rate)
    
    VCO_Cooler.constant(t + recapture_release_time, vco_cooler)
    VCO_Cooler.ramp(t + recapture_hold + recapture_release_time,
                    recapture_recomp_time,
                    vco_cooler,
                    imag_odt_vco_cooler,
                    adwin_ramp_sampling_rate)
    
    
    Coil_L1.set_PID(t + recapture_release_coil, LEM_Coil_L1)
    # Coil_L1.constant(t + recapture_release_coil-50*ms, 0.001)
    Coil_L1.ramp(t + recapture_release_coil, 0.1*ms, 0, recapture_coil1_load, adwin_ramp_sampling_rate)
    # Coil_L1.constant(t + recapture_release_coil, recapture_coil1_load)
    Coil_L1.ramp(t + recapture_hold + recapture_release_coil,
                 recapture_recomp_time,
                 recapture_coil1_load,
                 recapture_coil1_imag,
                 adwin_ramp_sampling_rate)
    
    Coil_R2.set_PID(t + recapture_release_coil, LEM_Coil_R2)
    # Coil_R2.constant(t + recapture_release_coil-50*ms, 0.001)
    Coil_R2.ramp(t + recapture_release_coil, 0.1*ms, 0, recapture_coil4_load, adwin_ramp_sampling_rate)
    # Coil_R2.constant(t + recapture_release_coil, recapture_coil4_load)
    Coil_R2.ramp(t + recapture_hold + recapture_release_coil,
                 recapture_recomp_time,
                 recapture_coil4_load,
                 recapture_coil4_imag,
                 adwin_ramp_sampling_rate)
    parameters.gradient_field_coil_l1 = recapture_coil1_imag
    parameters.gradient_field_coil_r2 = recapture_coil4_imag
    
    # Mixer_808_Tweezer.set_PID(t, None, set_output=0)
    # Mixer_808_Tweezer.constant(t, 0)
    # Mixer_Tweezer.constant(t, 0)
    
    # Calculate end time: latest action is at (recapture_hold + recapture_release_time/coil + recapture_recomp_time)
    t += recapture_hold + max(recapture_release_time, recapture_release_coil) + recapture_recomp_time + mot_recapture_delay
    
    return t

# =============================================================================
# Block 6: MOT Imaging
# =============================================================================
def mot_imaging(t, parameters):
    """MOT Imaging sequence"""
    
    Trigger_Camera.trigger(t + imag_mot_start, 30*ms)
    
    Switch_Absorption_AOM.go_high(t - 10*ms)
    
    VCO_Repump.constant(t + imag_mot_freq_rep_start, imag_mot_vco_repump)
    Mixer_Cooler.ramp(t + imag_mot_power_cool_start, 0.001*ms, 0, imag_mot_power_cooler, adwin_ramp_sampling_rate)
    Mixer_Repump.ramp(t + imag_mot_power_rep_start, 0.001*ms, 0, imag_mot_power_repump, adwin_ramp_sampling_rate)
    VCO_Cooler.constant(t + imag_mot_freq_cool_start, imag_mot_vco_cooler)
    
    Coil_R1_plus_L2.ramp(t + imag_mot_coil23_start, 0.01*ms, 0, imag_mot_coil23, adwin_ramp_sampling_rate, units='G')
    parameters.offset_field = imag_mot_coil23
    Coil_L1.ramp(t + imag_mot_coil1_start, 0.01*ms, 0, imag_mot_coil1, adwin_ramp_sampling_rate)
    Coil_R2.ramp(t + imag_mot_coil1_start, 0.01*ms, 0, imag_mot_coil4, adwin_ramp_sampling_rate)
    parameters.gradient_field_coil_l1 = imag_mot_coil1
    parameters.gradient_field_coil_r2 = imag_mot_coil4
    
    # Letzte Aktion: Trigger_Camera.go_low bei t + imag_mot_start + 30*ms
    return t + imag_mot_start + 30*ms

# =============================================================================
# Block 7: ODT Imaging
# =============================================================================
def odt_imaging(t, parameters):
    """ODT Imaging sequence"""
    
    MOT_Counting.expose(t + imag_odt_start, trigger_duration = 5*us, name = 'MOT_Counting')
    # Side_Imaging.expose(t + imag_odt_start - side_imaging_camera_delay, trigger_duration = 5*us, name = 'Side_Image')
        
    
    Shutter_Cooler.go_low(t + imag_odt_shutter_cooler)
    Shutter_Repump.go_low(t + imag_odt_shutter_repump)
    Shutter_808.go_low(t - 20*ms)
    
    # VCO_Repump.ramp(t + imag_odt_freq_rep_start, 0.001*ms, vco_repump_comp, imag_odt_vco_repump, adwin_ramp_sampling_rate)
    # Mixer_Repump.ramp(t + imag_odt_power_rep_start, 0.001*ms, 0, imag_odt_power_repump, adwin_ramp_sampling_rate)
    # VCO_Cooler.ramp(t + imag_odt_freq_cool_start, 0.001*ms, vco_cooler_comp, imag_odt_vco_cooler, adwin_ramp_sampling_rate)
    # Mixer_Cooler.ramp(t + imag_odt_power_cool_start, 0.001*ms, 0, imag_odt_power_cooler, adwin_ramp_sampling_rate)
    
    VCO_Repump.constant(t + imag_odt_freq_rep_start, imag_odt_vco_repump)
    Mixer_Repump.constant(t + imag_odt_power_rep_start, imag_odt_power_repump)
    VCO_Cooler.constant(t + imag_odt_freq_cool_start, imag_odt_vco_cooler)
    Mixer_Cooler.constant(t + imag_odt_power_cool_start, imag_odt_power_cooler)

    # Coil_L1.ramp(t + imag_odt_coil1_start, 0.01*ms, 0, imag_odt_coil1, adwin_ramp_sampling_rate)
    # Coil_R1_plus_L2.ramp(t + imag_odt_coil23_start, 0.01*ms, 0, imag_odt_coil23, adwin_ramp_sampling_rate)
    # Coil_R2.ramp(t + imag_odt_coil4_start, 0.01*ms, 0, imag_odt_coil4, adwin_ramp_sampling_rate)
    
    Coil_L1.constant(t + imag_odt_coil1_start, imag_odt_coil1)
    Coil_R1_plus_L2.constant(t + imag_odt_coil23_start, imag_odt_coil23, units='G')
    parameters.offset_field = imag_odt_coil23
    Coil_R2.constant(t + imag_odt_coil4_start, imag_odt_coil4)
    
    Coil_L1.constant(t + imag_odt_start + svodt + mot_camera_delay, 0)
    Coil_R2.constant(t + imag_odt_start + svodt + mot_camera_delay, 0)
    Mixer_Repump.constant(t + imag_odt_start + svodt + mot_camera_delay, 0)
    Mixer_Cooler.constant(t + imag_odt_start + svodt + mot_camera_delay, 0)
    
    # Deactivate Tweezer PID before setting to zero
    Mixer_Tweezer.set_PID(t, None, set_output=0)
    # Mixer_Tweezer.constant(t, 0)
    
    # Letzte Aktion: Coil_L1/R2.constant bei t + imag_odt_start + svodt
    return t + imag_odt_start + svodt + 100 * ms

# =============================================================================
# Block 8: ODT Insitu
# =============================================================================
def odt_insitu(t, parameters):
    """ODT Insitu imaging"""
    
    Trigger_Camera.trigger(t + imag_insitu_start, 1*ms)
    
    Shutter_Cooler.go_low(t - 10*ms)
    Shutter_Repump.go_low(t - 10*ms)
    Shutter_Push_Beam.go_high(t - 5.5*ms)
    
    VCO_Repump.ramp(t, 0.001*ms, vco_repump_comp, imag_insitu_vco_repump, adwin_ramp_sampling_rate)
    Mixer_Repump.constant(t, imag_insitu_power_repump)
    Mixer_Repump.constant(t + imag_insitu_flash_time, 0)
    
    VCO_Cooler.ramp(t, 0.001*ms, vco_cooler_comp, imag_insitu_vco_cooler, adwin_ramp_sampling_rate)
    Mixer_Cooler.constant(t, imag_insitu_power_cooler)
    Mixer_Cooler.constant(t + imag_insitu_flash_time, 0)
    
    # Deactivate ODT PIDs before setting to zero
    Mixer_HODT.set_PID(t - 0.02*ms, None, set_output=0)
    Mixer_VODT.set_PID(t - 0.02*ms, None, set_output=0)
    Mixer_Tweezer.set_PID(t - 0.02*ms, None, set_output=0)
    
    Mixer_HODT.constant(t - 0.01*ms, 0)
    Mixer_VODT.constant(t - 0.01*ms, 0)
    Mixer_Tweezer.constant(t - 0.01*ms, 0)
    
    Coil_L1.constant(t + 40*ms, 0)
    Coil_R2.constant(t + 40*ms, 0)
    
    # Letzte Aktion: Coil_L1/R2.constant bei t + 40*ms
    return t + 40*ms

def reset(t, parameters):
    
    t += shutter_delay + 10 * ms
    
    t_max = t
    
    Shutter_VODT.close(t)
    Shutter_eHODT.close(t)
    Shutter_Imaging1.close(t)
    Shutter_Imaging2.close(t)
    
    if use_hodt:
        Shutter_HODT.open(t-shutter_delay)
        Mixer_HODT.set_PID(t-shutter_delay, None)
        Mixer_HODT.constant(t-shutter_delay, 0)
        Mixer_HODT.set_PID(t, Photodiode_HODT)
        Mixer_HODT.constant(t, hodt_logging_power)
        Trigger_HODT_PD_Logging.go_high(t + 1*ms)
        Trigger_HODT_PD_Logging.go_low(t + 1*ms + 0.01*ms)
        Mixer_HODT.set_PID(t + hodt_logging_exposure, None)
        Mixer_HODT.constant(t + hodt_logging_exposure, 0)
        Shutter_HODT.close(t + hodt_logging_exposure)
        Mixer_HODT.constant(t + hodt_logging_exposure + shutter_delay, hodt_power_heating)
        t_max = max(t_max, t + hodt_logging_exposure + shutter_delay)
    else:
        Shutter_HODT.close(t)
        Mixer_HODT.set_PID(t + shutter_delay, None)
        Mixer_HODT.constant(t + shutter_delay, hodt_power_heating)
        t_max = max(t_max, t + shutter_delay)
        
    if use_tweezer:
        Shutter_Tweezer.open(t-shutter_delay)
        Mixer_Tweezer.set_PID(t, Photodiode_Tweezer_Gain50)
        Mixer_Tweezer.constant(t, parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(tweezer_logging_power))
        Mixer_Tweezer.set_PID(t + tweezer_logging_exposure, None)
        Mixer_Tweezer.constant(t + tweezer_logging_exposure, 0)
        Shutter_Tweezer.close(t + tweezer_logging_exposure)
        Mixer_Tweezer.constant(t + tweezer_logging_exposure + shutter_delay, tweezer_power_heating)
        t_max = max(t_max, t + tweezer_logging_exposure + shutter_delay)
    else:
        Shutter_Tweezer.close(t)
        Mixer_Tweezer.set_PID(t + shutter_delay, None)
        Mixer_Tweezer.constant(t + shutter_delay, tweezer_power_heating)
        t_max = max(t_max, t + shutter_delay)
    if use_tweezer_812:
        Mixer_808_Tweezer.constant(t-shutter_delay, 0)
        Shutter_808.open(t-shutter_delay)
        Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain50)
        Mixer_808_Tweezer.constant(t, parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(tweezer_812_logging_power))
        Mixer_808_Tweezer.set_PID(t + tweezer_logging_exposure, None)
        Mixer_808_Tweezer.constant(t + tweezer_logging_exposure, 0)
        Shutter_808.close(t + tweezer_logging_exposure)
        Mixer_808_Tweezer.constant(t + tweezer_logging_exposure + shutter_delay, tweezer_812_power_heating)
        t_max = max(t_max, t + tweezer_logging_exposure + shutter_delay)
    else:
        Shutter_808.close(t)
        Mixer_808_Tweezer.set_PID(t + shutter_delay, None)
        Mixer_808_Tweezer.constant(t + shutter_delay, tweezer_812_power_heating)
        t_max = max(t_max, t + shutter_delay)
    
    # Single shared monitoring trigger for whichever tweezers are on
    if use_tweezer or use_tweezer_812:
        Trigger_Monitoring.go_high(t + 1*ms)
        Trigger_Monitoring.go_low(t + 1*ms + 0.01*ms)
    
    Switch_Imaging1_AOM.go_high(t)
    Switch_Imaging2_AOM.go_high(t)
    
    # Turn off all magnetic field coils
    Switch_Coil_R2.go_low(t)
    Switch_Coil_L1.go_low(t)
    Switch_Coil_R1_plus_L2.go_low(t)
    Coil_R1_plus_L2.set_PID(t, None)
    Coil_L1.set_PID(t, None)
    Coil_R2.set_PID(t, None)
    Coil_R1_plus_L2.constant(t, 0)
    parameters.offset_field = 0
    Coil_L1.constant(t, 0)
    Coil_R2.constant(t, 0)
    
    # Reset DDS with backup trigger if any were missed
    DDS_RF.set_frequency(t, rf_balancing_freq, rf_balancing_power, 0)
    DDS_RF.trigger(t + 1*ms, 0.01*ms)
    DDS_RF.trigger(t + 2*ms, 0.01*ms)
    DDS_RF.trigger(t + 3*ms, 0.01*ms)
    DDS_RF.trigger(t + 4*ms, 0.01*ms)
    DDS_RF.trigger(t + 5*ms, 0.01*ms)
    t_max = max(t_max, t + 5*ms)
    
    Shutter_2D_MOT.open(t)
    Shutter_Cooler.open(t)
    Shutter_Repump.open(t)
    
    VCO_Repump.constant(t, vco_repump)
    VCO_Cooler.constant(t, vco_cooler)
    Mixer_Cooler.constant(t, power_cooler_load)
    Mixer_Repump.constant(t, power_repump_load)
    
    Trigger_MOT_Logging.go_high(t)
    Trigger_MOT_Logging.go_low(t + 0.5*ms)
    
    
    # Deactivate all ODT/Tweezer PIDs in reset
    Mixer_HODT.set_PID(t - 0.01*ms, None, set_output=hodt_power_heating)
    Mixer_VODT.set_PID(t - 0.01*ms, None, set_output=vodt_power_heating)
    Mixer_eHODT.set_PID(t - 0.01*ms, None, set_output=0)
    Mixer_Tweezer.set_PID(t - 0.01*ms, None, set_output=tweezer_power_heating)
    Mixer_808_Tweezer.set_PID(t - 0.01*ms, None, set_output=tweezer_812_power_heating)
    
    Mixer_HODT.constant(t, hodt_power_heating)
    Mixer_VODT.constant(t, vodt_power_heating)
    Mixer_Tweezer.constant(t, tweezer_power_heating)
    
    return t_max

def logging(t, parameters):
    """Trigger logging during MOT loading"""
    
    
    Trigger_MOT_Logging.trigger(t, trigger_duration)
    
    return t + trigger_duration


def shooting(t, parameters, imaging1=False, imaging2=False):

    if imaging1:
        Shutter_Imaging1.open(t - shutter_delay)
        Switch_Imaging1_AOM.go_low(t - shutter_delay)

        Switch_Imaging1_AOM.go_high(t)
        t += shooting_duration
        Switch_Imaging1_AOM.go_low(t + shooting_duration)

        Shutter_Imaging1.close(t + shooting_duration)
        Switch_Imaging1_AOM.go_high(t + shooting_duration + shutter_delay)

    if imaging2:
        Shutter_Imaging2.open(t - shutter_delay)
        Switch_Imaging2_AOM.go_low(t - shutter_delay)

        Switch_Imaging2_AOM.go_high(t)
        Switch_Imaging2_AOM.go_low(t + shooting_duration)

        Shutter_Imaging2.close(t + shooting_duration)
        Switch_Imaging2_AOM.go_high(t + shooting_duration + shutter_delay)

    if imaging1 or imaging2:
        t += shooting_duration + shutter_delay

    return t



def flashing(t, parameters):
    Flashing_AOM_Rigol.set_channel(1, waveform='SIN', freq=80*MHz, amp=parameters.rf_amplitude_conversion.dbm_to_vpp(flashing_beam_1_power), impedance='50')
    Flashing_AOM_Rigol.set_channel(2, waveform='SIN', freq=80*MHz, amp=parameters.rf_amplitude_conversion.dbm_to_vpp(flashing_beam_2_power), impedance='50')
    
    # Ramp offset field to flashing magnetic field
    if flashing_offset_field != parameters.offset_field or parameters.gradient_field_coil_l1 != flashing_magnetic_field_gradient_coil_l1:
        # t += 10*ms
        Coil_L1.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                     flashing_magnetic_field_ramp_duration, 
                     quintic_smoothstep,
                     parameters.gradient_field_coil_l1, 
                     flashing_magnetic_field_gradient_coil_l1, 
                     samplerate = adwin_ramp_sampling_rate)
        Coil_R2.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                     flashing_magnetic_field_ramp_duration,
                     quintic_smoothstep,
                     parameters.gradient_field_coil_r2,
                     flashing_magnetic_field_gradient_coil_r2,
                     samplerate = adwin_ramp_sampling_rate)
        Coil_R1_plus_L2.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                            flashing_magnetic_field_ramp_duration,
                            quintic_smoothstep,
                            parameters.offset_field,
                            flashing_offset_field * shutoff,
                            samplerate = adwin_ramp_sampling_rate, units='G')
        parameters.offset_field = flashing_offset_field * shutoff
        parameters.gradient_field_coil_l1 = flashing_magnetic_field_gradient_coil_l1
        parameters.gradient_field_coil_r2 = flashing_magnetic_field_gradient_coil_r2
        # t+=50*ms

    if flashing_ramp_up_tweezer:
        Mixer_Tweezer.set_PID(t - flashing_tweezer_ramp_duration, Photodiode_Tweezer_Gain1, set_output='last')
        Mixer_Tweezer.ramp(t - flashing_tweezer_ramp_duration, 
                           flashing_tweezer_ramp_duration, 
                           parameters.tweezer_pd_gain1_unit_conversion.uW_to_base(parameters.tweezer_power), 
                           parameters.tweezer_pd_gain1_unit_conversion.uW_to_base(flashing_tweezer_power), 
                           adwin_ramp_sampling_rate)
        parameters.tweezer_power = flashing_tweezer_power
    
    # Turn off AOMs before opening shutters
    Switch_Imaging1_AOM.go_low(t - 2*shutter_delay)
    Switch_Imaging2_AOM.go_low(t - 2*shutter_delay)
    
    # Open imaging shutters
    Shutter_Imaging1.open(t - 5.5*ms)
    Shutter_Imaging2.open(t - 5.5*ms)

    Shutter_Orca_1.open(t - 500*ms)
    Shutter_Orca_2.open(t - 13*ms)

    Flashing_Rigol.set_channel(channel=1, waveform='SQU', freq=flashing_pulse_frequency, amp=5, offset=2.5, duty_cycle=flashing_duty_cycle, impedance='INF')
    Flashing_Rigol.set_channel(channel=2, waveform='SQU', freq=flashing_pulse_frequency, amp=5, offset=2.5, duty_cycle=flashing_duty_cycle, impedance='INF')
    Flashing_Rigol.sync_phase()

    Orca.expose(t-orca_trigger_delay, trigger_duration=1*us, name="Orca_Image")
    # Side_Imaging.expose(t - side_imaging_camera_delay, trigger_duration = 5*us, name = 'Side_Image')
    # MOT_Counting.expose(t - mot_camera_delay, trigger_duration = 5*ms, name = 'MOT_Counting')
    # Flashing pulse

    Photodiode_Flashing.acquire('Flashing', t-1*ms, t+flashing_duration+1*ms)

    Switch_Imaging1_AOM.go_high(t)
    Switch_Imaging2_AOM.go_high(t)
    #Flashing_Rigol.set_burst(t-0.0*us, channel=1, mode='GAT', duration=flashing_duration, start_phase=flashing_laser1_starting_phase)
    #Flashing_Rigol.set_burst(t-0.0*us, channel=2, mode='GAT', duration=flashing_duration, start_phase=flashing_laser2_starting_phase)
    # Delay channel 2 by a fraction of the pulse period relative to channel 1 (e.g. 1/2 -> half a period).
    # The two channels have a fixed intrinsic timing offset (ch2 output lags ch1 by ~200 ns for simultaneous
    # triggers), which is compensated here so the fraction is frequency independent. Burst delays must be
    # non-negative, so whichever channel has to start later gets the delay. No wrapping modulo the period,
    # otherwise one channel would pulse twice before the other one starts.
    flashing_ch2_intrinsic_lag = 200*ns
    flashing_relative_delay = flashing_laser1_delay_fraction/flashing_pulse_frequency - flashing_ch2_intrinsic_lag
    flashing_ch1_delay = max(0.0, -flashing_relative_delay)
    flashing_ch2_delay = max(0.0, flashing_relative_delay)
    Flashing_Rigol.set_burst(t, channel=1, mode='TRIG', ncycles=int(flashing_duration*flashing_pulse_frequency), start_phase=flashing_laser1_starting_phase, delay=flashing_ch1_delay)
    Flashing_Rigol.set_burst(t, channel=2, mode='TRIG', ncycles=int(flashing_duration*flashing_pulse_frequency), start_phase=flashing_laser2_starting_phase, delay=flashing_ch2_delay)
    t += flashing_duration + 1*us
    Switch_Imaging1_AOM.go_low(t)
    Switch_Imaging2_AOM.go_low(t)
    
    # Close imaging shutters after flashing
    Shutter_Imaging1.close(t)
    Shutter_Imaging2.close(t)
    Shutter_Orca_1.close(t-7*ms)
    Shutter_Orca_2.close(t+100*ms)

    
    # Turn on AOMs again after closing the shutters
    Switch_Imaging1_AOM.go_high(t + shutter_delay)
    Switch_Imaging2_AOM.go_high(t + shutter_delay)

    return t

def measure_scattering_rate(t, parameters):

    if flashing_offset_field != parameters.offset_field or odt_prep_gradient_coil_l1 != flashing_magnetic_field_gradient_coil_l1:
            Coil_L1.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                         flashing_magnetic_field_ramp_duration, 
                         quintic_smoothstep,
                         odt_prep_gradient_coil_l1, 
                         flashing_magnetic_field_gradient_coil_l1, 
                         samplerate = adwin_ramp_sampling_rate)
            Coil_R2.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                         flashing_magnetic_field_ramp_duration,
                         quintic_smoothstep,
                         odt_prep_gradient_coil_r2,
                         flashing_magnetic_field_gradient_coil_r2,
                         samplerate = adwin_ramp_sampling_rate)
            Coil_R1_plus_L2.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                                flashing_magnetic_field_ramp_duration,
                                quintic_smoothstep,
                                parameters.offset_field,
                                flashing_offset_field * shutoff,
                                samplerate = adwin_ramp_sampling_rate, units='G')
            parameters.offset_field = flashing_offset_field * shutoff

    Switch_Imaging1_AOM.go_low(t - 2*shutter_delay)

    Shutter_Imaging1.open(t - 5.5*ms)

    Shutter_Orca_1.open(t - 500 * ms)
    Shutter_Orca_2.open(t - 13 * ms)

    Flashing_Rigol.set_channel(channel=scattering_rate_axis, waveform='SQU', freq=flashing_pulse_frequency, amp=5, offset=2.5, duty_cycle=flashing_duty_cycle, impedance='INF')
    # Flashing_Rigol.set_channel(channel=2, waveform='SQU', freq=flashing_pulse_frequency, amp=5, offset=2.5, duty_cycle=flashing_duty_cycle, impedance='INF')
    # Flashing_Rigol.sync_phase()

    Orca.expose(t-orca_trigger_delay, trigger_duration=1*us, name="Orca_Image")

    Switch_Imaging1_AOM.go_high(t)

    if scattering_rate_axis == 2:
        Flashing_Rigol_ch1_trigger.trigger(t, duration = 1*us)
    Flashing_Rigol.set_burst(t, channel=scattering_rate_axis, mode='TRIG', ncycles=1, start_phase=180, delay=0)

    t += scattering_rate_tof + 1/flashing_pulse_frequency

    if scattering_rate_axis == 2:
            Flashing_Rigol_ch1_trigger.trigger(t, duration = 1*us)
    Flashing_Rigol.set_burst(t, channel=scattering_rate_axis, mode='TRIG', ncycles=1, start_phase=180, delay=0)

    t += 1/flashing_pulse_frequency

    Switch_Imaging1_AOM.go_low(t)

    Shutter_Imaging1.close(t)
    Shutter_Orca_1.close(t-7*ms)
    Shutter_Orca_2.close(t+100*ms)

    Switch_Imaging1_AOM.go_high(t+shutter_delay)

    

    return t

def dark_spot_odt(t, parameters):
    
    t += dark_spot_odt_delay
    
    Mixer_808_Shielding.constant(t - shutter_delay, 0)
    Shutter_Shielding.open(t - shutter_delay)

    Mixer_808_Shielding.set_PID(t, Photodiode_Shielding)
    Mixer_808_Shielding.ramp(t,
                             dark_spot_odt_on_ramp_duration,
                             0,
                             dark_spot_odt_power,
                             adwin_ramp_sampling_rate)
    
    
    # Mixer_808_Tweezer.constant(t - shutter_delay, 0)
    # Shutter_808.open(t - shutter_delay)
    
    # Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain1, set_output=0)
    # Mixer_808_Tweezer.ramp(t, 
    #                        dark_spot_odt_on_ramp_duration, 
    #                        0, 
    #                        parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(dark_spot_odt_power), 
    #                        adwin_ramp_sampling_rate)
    # parameters.tweezer_812_power = dark_spot_odt_power
    
    
    # Mixer_Tweezer.constant(t - shutter_delay, 0)
    # Shutter_Tweezer.open(t - shutter_delay)
    
    # Mixer_Tweezer.set_PID(t, Photodiode_Tweezer_Gain1, set_output=0)
    # Mixer_Tweezer.ramp(t, 
    #                    dark_spot_odt_on_ramp_duration,
    #                    0,
    #                    parameters.tweezer_pd_gain1_unit_conversion.mW_to_base(5),
    #                    adwin_ramp_sampling_rate)
    # parameters.tweezer_power = 5
    
    
    t += dark_spot_odt_on_ramp_duration + dark_spot_odt_hold_duration
    
    
    
    
    return t

# =============================================================================
# Block 13: HODT
# =============================================================================
def hodt(t, parameters, t_odt_prep):
    """Horizontal Optical Dipole Trap loading and evaporation"""

    HODT_mirror.move(hodt_mirror_position_x, hodt_mirror_position_y)
    
    t += hodt_start_delay
    
    Mixer_HODT.constant(t - 2*shutter_delay, 0)
    Shutter_HODT.open(t - shutter_delay)
    
    Mixer_HODT.set_PID(t, Photodiode_HODT)
    Mixer_HODT.ramp(t, 
                    hodt_power_on_ramp_duration, 
                    hodt_photodiode_offset,
                    parameters.hodt_pd_gain1_unit_conversion.mW_to_base(hodt_initial_power),
                    adwin_ramp_sampling_rate
                    )
    t += hodt_power_on_ramp_duration
    parameters.hodt_power = hodt_initial_power
    
    t = max(t, t_odt_prep)
    
    Mixer_HODT.ramp(t,
                    hodt_ramp_to_plain_evap_depth_duration,
                    parameters.hodt_pd_gain1_unit_conversion.mW_to_base(parameters.hodt_power),
                    parameters.hodt_pd_gain1_unit_conversion.mW_to_base(hodt_plain_evap_power),
                    adwin_ramp_sampling_rate
                    )
    parameters.hodt_power = hodt_plain_evap_power
    
    t += hodt_ramp_to_plain_evap_depth_duration + hodt_plain_evap_duration
    
    # Mixer_HODT.ramp(t,
    #                 hodt_evap_ramp_duration,
    #                 parameters.hodt_pd_gain1_unit_conversion.mW_to_base(parameters.hodt_power),
    #                 parameters.hodt_pd_gain1_unit_conversion.mW_to_base(hodt_evap_end_power),
    #                 adwin_ramp_sampling_rate
    #                 )
    Mixer_HODT.customramp(t,
                    hodt_evap_ramp_duration,
                    exponential_ramp,
                    parameters.hodt_pd_gain1_unit_conversion.mW_to_base(parameters.hodt_power),
                    parameters.hodt_pd_gain1_unit_conversion.mW_to_base(hodt_evap_end_power),
                    hodt_evap_ramp_duration / 5,
                    samplerate=adwin_ramp_sampling_rate
                    )
    parameters.hodt_power = hodt_evap_end_power
    
    t += hodt_evap_ramp_duration + hodt_hold_duration_after_evap
    
    if hodt_shut_off:
        Mixer_HODT.constant(t, 0)
        Shutter_HODT.close(t)
        Mixer_HODT.set_PID(t, None)
        Mixer_HODT.constant(t + shutter_delay, hodt_power_heating)
    
    # Mixer_HODT.constant(t + hodt_shutter_start - 10*ms, 0)
    # Shutter_HODT.open(t + hodt_shutter_start)
    
    # # Activate HODT PID
    # Mixer_HODT.set_PID(t + hodt_power_start, Photodiode_HODT, set_output=hodt_photodiode_offset)
    
    
    #Mixer_HODT.constant(t + hodt_power_start - aom_on_delay, 0)
    # Mixer_HODT.customramp(
    #     t + hodt_power_start,
    #     hodt_power_ramp,
    #     quadratic_ramp,
    #     hodt_photodiode_offset,
    #     hodt_power_initial,
    #     samplerate=adwin_ramp_sampling_rate,
    # )
    # Mixer_HODT.ramp(
    #     t + hodt_power_start,
    #     hodt_power_ramp,
    #     hodt_photodiode_offset,
    #     hodt_power_initial,
    #     adwin_ramp_sampling_rate
    # )
    
    # if use_vodt:
    #     Mixer_HODT.customramp(
    #         t + hodt_power_start + hodt_power_ramp + hodt_evap_plain_time,
    #         hodt_evap_ramp,
    #         quadratic_ramp,
    #         hodt_power_initial,
    #         hodt_power_evap_end,
    #         samplerate=adwin_ramp_sampling_rate
    #     )
    #     # Mixer_HODT.ramp(t + hodt_power_start + hodt_evap_plain_time,
    #     #                 hodt_evap_ramp,
    #     #                 hodt_power_initial,
    #     #                 hodt_power_evap_end,
    #     #                 adwin_ramp_sampling_rate
    #     #                 )
    #     Mixer_HODT.set_PID(t + hodt_power_start + hodt_evap_plain_time + hodt_evap_ramp, None, set_output=0)
    
    # Letzte Aktion: Mixer_HODT.ramp endet bei hodt_power_start + hodt_power_ramp
    return t

# =============================================================================
# Block 14: HODT Modulation
# =============================================================================
def hodt_modulation(t, parameters):
    """HODT power modulation for parametric heating"""
    
    DOUT_Channel29.trigger(t + hodt_mod_trigger, 0.02*ms)
    
    # Sinusoidal modulation on Mixer_HODT
    # modulation_depth = hodt_mod_depth, period = hodt_mod_period
    # Duration: hodt_mod_time
    
    # Letzte Aktion: DOUT_Channel29 trigger
    return t + hodt_mod_trigger + 0.02*ms

# =============================================================================
# Block 15: eHODT
# =============================================================================
def ehodt(t, parameters):
    """Enhanced HODT evaporation sequence"""
    
    Shutter_eHODT.go_high(t + ehodt_start)
    
    Mixer_eHODT.ramp(t + ehodt_start, 0.1*ms, 
                     ehodt_power_heating, 
                     ehodt_evap_start, 
                     adwin_ramp_sampling_rate)
    
    # Quadratic evaporation ramp
    evap_steps = 10
    for i in range(evap_steps):
        t_rel_start = i / evap_steps
        t_rel_end = (i+1) / evap_steps
        power_start = ehodt_evap_start - (ehodt_evap_start - ehodt_evap_end) * t_rel_start**2
        power_end = ehodt_evap_start - (ehodt_evap_start - ehodt_evap_end) * t_rel_end**2
        step_duration = ehodt_evap_time / evap_steps
        Mixer_eHODT.ramp(t + ehodt_evap_delay + i * step_duration, step_duration, 
                         power_start, power_end, adwin_ramp_sampling_rate)
    
    # Letzte Aktion: Evaporation ramp endet bei ehodt_evap_delay + ehodt_evap_time
    return t + ehodt_evap_delay + ehodt_evap_time

# =============================================================================
# Block 16: eHODT Modulation
# =============================================================================
def ehodt_modulation(t, parameters):
    """eHODT power modulation"""
    
    # Sinusoidal modulation on Mixer_eHODT
    # modulation_depth = ehodt_mod_depth, period = ehodt_mod_period
    # Duration: ehodt_mod_time
    
    # Keine digitale/analoge Aktionen definiert - Modulation ist TODO
    return t

def tweezer_812(t, parameters):

    t += tweezer_812_delay

    Mixer_808_Tweezer.constant(t - shutter_delay, 0)
    Shutter_808.open(t-shutter_delay)

    # if parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(tweezer_812_initial_power) < 3:
    #     Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain1, set_output=0)
    #     Mixer_808_Tweezer.ramp(t, tweezer_812_power_on_ramp_duration, 0, parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(tweezer_812_initial_power), adwin_ramp_sampling_rate)

    #     t += tweezer_812_power_on_ramp_duration
        
    #     t += tweezer_812_plain_evap_duration
        
    #     Mixer_808_Tweezer.ramp(t, tweezer_812_evap_ramp_duration, parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(tweezer_812_initial_power), parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(tweezer_812_evap_end_power), adwin_ramp_sampling_rate)

    #     t += tweezer_812_evap_ramp_duration + tweezer_812_hold_after_evap_duration
    # else:
    Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain50, set_output=0)
    Mixer_808_Tweezer.ramp(t, tweezer_812_power_on_ramp_duration, 0, parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(tweezer_812_initial_power), adwin_ramp_sampling_rate)
    parameters.tweezer_812_power = tweezer_812_initial_power
    
    t += tweezer_812_power_on_ramp_duration + tweezer_812_plain_evap_duration

    Mixer_808_Tweezer.ramp(t, tweezer_812_evap_ramp_duration, parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(tweezer_812_initial_power), parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(tweezer_812_evap_end_power), adwin_ramp_sampling_rate)
    parameters.tweezer_812_power = tweezer_812_evap_end_power
    
    t += tweezer_812_evap_ramp_duration + tweezer_812_hold_after_evap_duration
        
        #Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain1, set_output='last')
        #Mixer_808_Tweezer.constant(t, parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(parameters.tweezer_812_power))

    return t



# =============================================================================
# Block 17: Shielding
# =============================================================================
def shielding(t, parameters):
    """Shield beam for atom protection"""
    
    Shutter_808.go_high(t + shield_start)
    
    Mixer_808_Shielding.ramp(t + shield_start, shield_ramp_up,
                      8, shield_power, adwin_ramp_sampling_rate)
    
    Mixer_808_Shielding.constant(t + shield_start + shield_ramp_up, shield_power)
    
    Mixer_808_Shielding.ramp(t + shield_end, shield_ramp_down,
                      shield_power, shield_power_end, adwin_ramp_sampling_rate)
    
    Mixer_808_Shielding.constant(t + shield_end + shield_ramp_down, shield_power_end)
    
    Mixer_Tweezer.ramp(t + shield_start, 1*ms,
                       tweezer_power_heating, 
                       tweezer_power_heating + shield_tweezer_offset,
                       adwin_ramp_sampling_rate)
    
    # Letzte Aktion: Mixer_808_Shielding.constant bei shield_end + shield_ramp_down
    return t + shield_end + shield_ramp_down

# =============================================================================
# Block 18: Shielding Mod
# =============================================================================
def shielding_mod(t, parameters):
    """Shield beam modulation"""
    
    DOUT_Channel30.trigger(t + shield_mod_start, 0.02*ms)
    
    # Sinusoidal modulation on Mixer_808_Shielding
    # modulation_depth = shield_mod_depth, period = shield_mod_period
    
    # Letzte Aktion: DOUT_Channel30 trigger
    return t + shield_mod_start + 0.02*ms

# =============================================================================
# Block 19: ODT Prep
# =============================================================================
def odt_prep(t, parameters):
    """ODT preparation - shutting off MOT beams and ramping magnetic fields"""
    
    Shutter_Cooler.close(t)
    Shutter_Repump.close(t + 5*ms)
    
    t += odt_prep_cooler_off
    
    Switch_Coil_R2.go_low(t)
    Switch_Coil_L1.go_low(t)

    Coil_R2.set_PID(t, None)
    Coil_L1.set_PID(t, None)
    Coil_R2.constant(t, 0)
    Coil_L1.constant(t, 0)
    
    Mixer_Cooler.constant(t, 0)
    Mixer_Cooler.constant(t + aom_off_delay, odt_prep_cooler_heating)
    
    Mixer_Repump.constant(t, 0)
    Mixer_Repump.constant(t + aom_off_delay, odt_prep_repump_heating)
    
    Coil_R1_plus_L2.ramp(t, 
                         5*ms, 
                         0,
                         odt_prep_coil23_balance * shutoff, 
                         adwin_ramp_sampling_rate, units='G')
    parameters.offset_field = odt_prep_coil23_balance * shutoff
    
    DDS_RF.set_frequency(t, rf_balancing_freq, rf_balancing_power, 1)
    
    t += 5*ms
    
    t += 20*ms
    
    RF_Switch.go_high(t)
    t += odt_prep_rf_balance_duration
    RF_Switch.go_low(t)
    
    Coil_R1_plus_L2.ramp(t + 5*ms,
                         5*ms,
                         parameters.offset_field,
                         odt_prep_coil23_lz,
                         adwin_ramp_sampling_rate, units='G')
    parameters.offset_field = odt_prep_coil23_lz * shutoff
    
    t += 5*ms
    
    t += 20*ms
    
    #DDS_RF.set_frequency(t + odt_prep_cooler_off, rf_balancing_freq, rf_balancing_power, 1)
    # DDS_RF.set_frequency(t + odt_prep_cooler_off + odt_prep_rf_balance_duration + 20*ms, landau_zehner_2_to_3_center_frequency, 1, 0)
    DDS_RF.set_frequency_ramp(t,
                              landau_zehner_2_to_3_duration,
                              landau_zehner_2_to_3_center_frequency - landau_zehner_2_to_3_freqeuency_detuning/2,
                              landau_zehner_2_to_3_center_frequency + landau_zehner_2_to_3_freqeuency_detuning/2,
                              1, True)
    RF_Switch.go_high(t)
    t += landau_zehner_2_to_3_duration
    RF_Switch.go_low(t)
    
    Coil_R1_plus_L2.ramp(t,
                         5*ms,
                         parameters.offset_field,
                         odt_prep_coil23_transfer,
                         adwin_ramp_sampling_rate, units='G')
    parameters.offset_field = odt_prep_coil23_transfer * shutoff
    
    t += 5*ms

    if odt_prep_gradient != 0:
        Switch_Coil_L1.go_high(t)
        Switch_Coil_R2.go_high(t)
        Coil_L1.set_PID(t, LEM_Coil_L1)
        Coil_R2.set_PID(t, LEM_Coil_R2)
        Coil_L1.ramp(t, 5*ms, 0, odt_prep_gradient_coil_l1, adwin_ramp_sampling_rate)
        Coil_R2.ramp(t, 5*ms, 0, odt_prep_gradient_coil_r2, adwin_ramp_sampling_rate)
        t += 5*ms
        parameters.gradient_field_coil_l1 = odt_prep_gradient_coil_l1
        parameters.gradient_field_coil_r2 = odt_prep_gradient_coil_r2
    
    
    # Letzte Aktion: Coil_R1_plus_L2.ramp endet bei odt_prep_cooler_off + 10*ms
    return t

# =============================================================================
# Block 20: VODT
# =============================================================================
def vodt(t, parameters):
    
    t_hodt = t
    t += vodt_start_delay
    
    Mixer_VODT.constant(t - 2 * shutter_delay, 0)
    Shutter_VODT.open(t - shutter_delay)
    
    Mixer_VODT.set_PID(t, Photodiode_VODT)
    
    Mixer_VODT.ramp(t,
                    vodt_power_on_ramp_duration,
                    vodt_photodiode_offset,
                    parameters.vodt_pd_gain1_unit_conversion.mW_to_base(vodt_initial_power),
                    adwin_ramp_sampling_rate)
    parameters.vodt_power = vodt_initial_power
    t += vodt_power_on_ramp_duration
    
    t = max(t, t_hodt)
    
    Mixer_VODT.ramp(t,
                    vodt_ramp_to_plain_evap_depth_duration,
                    parameters.vodt_pd_gain1_unit_conversion.mW_to_base(parameters.vodt_power),
                    parameters.vodt_pd_gain1_unit_conversion.mW_to_base(vodt_plain_evap_power),
                    adwin_ramp_sampling_rate)
    parameters.vodt_power = vodt_plain_evap_power
    t += vodt_ramp_to_plain_evap_depth_duration + vodt_plain_evap_duration
    
    Mixer_VODT.customramp(t,
                    vodt_evap_ramp_duration,
                    exponential_ramp,
                    parameters.vodt_pd_gain1_unit_conversion.mW_to_base(parameters.vodt_power),
                    parameters.vodt_pd_gain1_unit_conversion.mW_to_base(vodt_evap_end_power),
                    vodt_evap_ramp_duration / 5,
                    samplerate=adwin_ramp_sampling_rate)
    parameters.vodt_power = vodt_evap_end_power
    t += vodt_evap_ramp_duration + vodt_hold_duration_after_evap
    
    if vodt_shut_off:
        Mixer_VODT.set_PID(t, None)
        Mixer_VODT.constant(t, 0)
        Shutter_VODT.close(t)
        Mixer_VODT.constant(t + shutter_delay, vodt_power_heating)
    
    # if use_tweezer or use_tweezer_812:
    
    #     Mixer_VODT.customramp(
    #         t + vodt_power_start + vodt_evap_plain_time,
    #         vodt_evap_ramp,
    #         quadratic_ramp,
    #         vodt_power_initial,
    #         vodt_power_evap_end,
    #         samplerate=adwin_ramp_sampling_rate
    #     )
    #     # Mixer_VODT.ramp(t + vodt_power_start + vodt_evap_plain_time,
    #     #                 vodt_evap_ramp,
    #     #                 vodt_power_initial,
    #     #                 vodt_power_evap_end,
    #     #                 adwin_ramp_sampling_rate
    #     #                 )
        
    #     Mixer_VODT.set_PID(t + vodt_power_start + vodt_evap_plain_time + vodt_evap_ramp, None, set_output=0)
    
    return t

# =============================================================================
# Block 21: VODT Modulation
# =============================================================================
def vodt_modulation(t, parameters):
    """VODT modulation for parametric excitation"""
    
    DOUT_Channel30.trigger(t + vodt_mod_delay, 0.02*ms)
    
    # Sinusoidal modulation on Mixer_VODT
    # modulation_depth = vodt_mod_depth, period = vodt_mod_period
    
    # Letzte Aktion: DOUT_Channel30 trigger
    return t + vodt_mod_delay + 0.02*ms

# =============================================================================
# Block 22: Tweezer
# =============================================================================
def tweezer(t, parameters):
    """Optical tweezer loading and evaporation"""
    
    t_start = t
    t += tweezer_start_delay
    
    Mixer_Tweezer.constant(t - 2*shutter_delay, 0)
    Shutter_Tweezer.open(t - shutter_delay)
    
    if parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(tweezer_initial_power) < 4:
        Mixer_Tweezer.set_PID(t, Photodiode_Tweezer_Gain50)
        Mixer_Tweezer.ramp(t,
                        tweezer_power_on_ramp_duration,
                        0,
                        parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(tweezer_initial_power),
                        adwin_ramp_sampling_rate)
        parameters.tweezer_power = tweezer_initial_power
        t += tweezer_power_on_ramp_duration
        
        t = max(t, t_start)
        
        Mixer_Tweezer.ramp(t,
                        tweezer_ramp_to_plain_evap_depth_duration,
                        parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(parameters.tweezer_power),
                        parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(tweezer_plain_evap_power),
                        adwin_ramp_sampling_rate)
        parameters.tweezer_power = tweezer_plain_evap_power
        t += tweezer_ramp_to_plain_evap_depth_duration
        
        t += tweezer_plain_evap_duration
        
        Mixer_Tweezer.customramp(t,
                            tweezer_evap_ramp_duration,
                            exponential_ramp,
                            parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(parameters.tweezer_power),
                            parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(tweezer_evap_end_power),
                            tweezer_evap_ramp_duration / 7,
                            samplerate = adwin_ramp_sampling_rate)
        parameters.tweezer_power = tweezer_evap_end_power
        t += tweezer_evap_ramp_duration + tweezer_hold_duration_after_evap
    
    else:
        Mixer_Tweezer.set_PID(t, Photodiode_Tweezer_Gain1)
        Mixer_Tweezer.ramp(t,
                        tweezer_power_on_ramp_duration,
                        0,
                        parameters.tweezer_pd_gain1_unit_conversion.uW_to_base(tweezer_initial_power),
                        adwin_ramp_sampling_rate)
        parameters.tweezer_power = tweezer_initial_power
        t += tweezer_power_on_ramp_duration

        t = max(t, t_start)
        
        Mixer_Tweezer.ramp(t,
                        tweezer_ramp_to_plain_evap_depth_duration,
                        parameters.tweezer_pd_gain1_unit_conversion.uW_to_base(parameters.tweezer_power),
                        parameters.tweezer_pd_gain1_unit_conversion.uW_to_base(tweezer_plain_evap_power),
                        adwin_ramp_sampling_rate)
        parameters.tweezer_power = tweezer_plain_evap_power
        t += tweezer_ramp_to_plain_evap_depth_duration
        
        t += tweezer_plain_evap_duration
        
        Mixer_Tweezer.customramp(t,
                            tweezer_evap_ramp_duration,
                            exponential_ramp,
                            parameters.tweezer_pd_gain1_unit_conversion.uW_to_base(parameters.tweezer_power),
                            parameters.tweezer_pd_gain1_unit_conversion.uW_to_base(tweezer_evap_end_power),
                            tweezer_evap_ramp_duration / 7,
                            samplerate = adwin_ramp_sampling_rate)
        parameters.tweezer_power = tweezer_evap_end_power
        t += tweezer_evap_ramp_duration + tweezer_hold_duration_after_evap
    
    # Mixer_Tweezer.constant(t + tweezer_shutter_start, 0)
    # Shutter_Tweezer.go_high(t + tweezer_shutter_start)
    
    # # Activate Tweezer PID
    # Mixer_Tweezer.set_PID(t + tweezer_power_start, Photodiode_Tweezer_Gain50, set_output=tweezer_photodiode_50gain_offset)
    
    
    # # Switch_Coil_R2.go_high(t + tweezer_grad_start - 20*ms)
    # # Switch_Coil_L1.go_high(t + tweezer_grad_start - 20*ms)
    
    # # Mixer_Tweezer.constant(t + tweezer_power_start - aom_on_delay, 0)
    
    # Mixer_Tweezer.ramp(t + tweezer_power_start,
    #                    tweezer_initial_ramp_duration,
    #                    0,
    #                    tweezer_power_initial,
    #                    adwin_ramp_sampling_rate_high,
    #                    units='mW')
    # # Mixer_Tweezer.constant(t + tweezer_power_start, tweezer_power_initial)
    
    # Mixer_Tweezer.ramp(t + tweezer_power_start + tweezer_initial_ramp_duration + tweezer_evap_plain_time,
    #                    tweezer_evap_ramp,
    #                    tweezer_power_initial,
    #                    tweezer_evap_end,
    #                    adwin_ramp_sampling_rate_high,
    #                    units='mW')
    
    # Letzte Aktion: Mixer_Tweezer evaporation ramp endet
    return t

# =============================================================================
# Block 23: Spilling
# =============================================================================
def spilling(t, parameters):
    
    initial_offset_field = parameters.offset_field

    if parameters.offset_field != spilling_offset_filed * shutoff:
        ramp_field = True
        Coil_R1_plus_L2.customramp(t,
                            spilling_coil_ramp_duration,
                            quintic_smoothstep,
                            parameters.offset_field,
                            spilling_offset_filed * shutoff,
                            samplerate=adwin_ramp_sampling_rate, 
                            units='G')
        parameters.offset_field = spilling_offset_filed * shutoff
    
    t += spilling_coil_ramp_duration
    
    # Switch_Coil_L1.go_high(t)
    # Switch_Coil_R2.go_high(t)
    # # Coil_L1.constant(t-100*ms, 0)
    # # Coil_R2.constant(t-100*ms, 0)
    # Coil_L1.set_PID(t, LEM_Coil_L1, set_output=0)
    # Coil_R2.set_PID(t, LEM_Coil_R2, set_output=0)
    # # Coil_L1.constant(t, 0.001)
    # # Coil_R2.constant(t, 0.001)
    

    initial_gradient_l1 = parameters.gradient_field_coil_l1
    initial_gradient_r2 = parameters.gradient_field_coil_r2

    if parameters.gradient_field_coil_l1 == 0 and parameters.gradient_field_coil_r2 == 0:
        Switch_Coil_L1.go_high(t)
        Switch_Coil_R2.go_high(t)
    
    Coil_L1.customramp(t, spilling_coil_ramp_duration, quintic_smoothstep, parameters.gradient_field_coil_l1, spilling_field_gradient, samplerate=adwin_ramp_sampling_rate)
    Coil_R2.customramp(t, spilling_coil_ramp_duration, quintic_smoothstep, parameters.gradient_field_coil_r2, spilling_field_gradient, samplerate=adwin_ramp_sampling_rate)
    t += spilling_coil_ramp_duration + 5 * ms
    
    initial_tweezer_power = parameters.tweezer_power

    Mixer_Tweezer.set_PID(t, Photodiode_Tweezer_Gain50, set_output='last')
    
    Mixer_Tweezer.ramp(t,
                        spilling_tweezer_ramp_duration,
                        parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(parameters.tweezer_power),
                        parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(spilling_depth),
                        adwin_ramp_sampling_rate)
    parameters.tweezer_power = spilling_depth
    
    t += spilling_tweezer_ramp_duration + spilling_hold_duration
    
    Mixer_Tweezer.ramp(t,
                        spilling_tweezer_ramp_duration,
                        parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(parameters.tweezer_power),
                        parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(initial_tweezer_power),
                        adwin_ramp_sampling_rate)
    parameters.tweezer_power = initial_tweezer_power
    
    t += spilling_tweezer_ramp_duration + 5 * ms
    
    
    Coil_L1.customramp(t, spilling_coil_ramp_duration, quintic_smoothstep, spilling_field_gradient, initial_gradient_l1, samplerate=adwin_ramp_sampling_rate)
    Coil_R2.customramp(t, spilling_coil_ramp_duration, quintic_smoothstep, spilling_field_gradient, initial_gradient_r2, samplerate=adwin_ramp_sampling_rate)
    parameters.gradient_field_coil_l1 = initial_gradient_l1
    parameters.gradient_field_coil_r2 = initial_gradient_r2
    t += spilling_coil_ramp_duration + 5 * ms
    # Switch_Coil_R2.go_low(t)
    # Switch_Coil_L1.go_low(t)
    # Coil_L1.set_PID(t, None)
    # Coil_R2.set_PID(t, None)
    # Coil_L1.constant(t, 0)
    # Coil_R2.constant(t, 0)
    
    if initial_offset_field != parameters.offset_field and spilling_ramp_back_field:
        Coil_R1_plus_L2.customramp(t,
                             spilling_coil_ramp_duration,
                             quintic_smoothstep,
                             parameters.offset_field,
                             initial_offset_field,
                             samplerate=adwin_ramp_sampling_rate, 
                             units='G')
        parameters.offset_field = initial_offset_field
        t += spilling_coil_ramp_duration
        
    return t

def spilling_812(t, parameters):

    initial_offset_field = parameters.offset_field
    initial_gradient_l1 = parameters.gradient_field_coil_l1
    initial_gradient_r2 = parameters.gradient_field_coil_r2

    if (initial_gradient_l1 != 0 or initial_gradient_r2 != 0) and parameters.offset_field != spilling_812_offset_field * shutoff:
        ramp_gradient_down = True
        Coil_L1.customramp(t, spilling_812_coil_ramp_duration, quintic_smoothstep, initial_gradient_l1, 0, samplerate=adwin_ramp_sampling_rate)
        Coil_R2.customramp(t, spilling_812_coil_ramp_duration, quintic_smoothstep, initial_gradient_r2, 0, samplerate=adwin_ramp_sampling_rate)
        parameters.gradient_field_coil_l1 = 0
        parameters.gradient_field_coil_r2 = 0
        t += spilling_812_coil_ramp_duration + 5 * ms
        Coil_L1.set_PID(t, None)
        Coil_R2.set_PID(t, None)
        Switch_Coil_R2.go_low(t)
        Switch_Coil_L1.go_low(t)

    if parameters.offset_field != spilling_812_offset_field * shutoff:
        ramp_field = True
        Coil_R1_plus_L2.customramp(t,
                            spilling_812_coil_ramp_duration,
                            quintic_smoothstep,
                            parameters.offset_field,
                            spilling_812_offset_field * shutoff,
                            samplerate=adwin_ramp_sampling_rate, 
                            units='G')
        parameters.offset_field = spilling_812_offset_field * shutoff
    
    t += spilling_812_coil_ramp_duration
    
    # # Ramp magnetic field to spilling magnetic field
    # Coil_R1_plus_L2.ramp(t, spilling_812_coil_ramp_duration,
    #                      parameters.offset_field,
    #                      spilling_812_offset_field * shutoff,
    #                      adwin_ramp_sampling_rate, units='G')
    # parameters.offset_field = spilling_812_offset_field * shutoff
    
    # t += spilling_812_coil_ramp_duration
    
    # if ramp_gradient_down:
    #     Switch_Coil_R2.go_high(t)
    #     Switch_Coil_L1.go_high(t)
        

    # Coil_L1.constant(t, 0.001)
    # Coil_R2.constant(t, 0.001)
    
    # t += 50*ms
    
    # # Turn on gradient field coils and enable PID
    # Switch_Coil_R2.go_high(t-500*us)
    # Switch_Coil_L1.go_high(t-500*us)
    # Coil_L1.set_PID(t, LEM_Coil_L1, set_output=0)
    # Coil_R2.set_PID(t, LEM_Coil_R2, set_output=0)

    if parameters.gradient_field_coil_l1 == 0 and parameters.gradient_field_coil_r2 == 0:
        Switch_Coil_L1.go_high(t)
        Switch_Coil_R2.go_high(t)
        Coil_L1.set_PID(t, LEM_Coil_L1)
        Coil_R2.set_PID(t, LEM_Coil_R2)
        
    Coil_L1.customramp(t, spilling_812_coil_ramp_duration, quintic_smoothstep, parameters.gradient_field_coil_l1, spilling_812_field_gradient, samplerate=adwin_ramp_sampling_rate)
    Coil_R2.customramp(t, spilling_812_coil_ramp_duration, quintic_smoothstep, parameters.gradient_field_coil_r2, spilling_812_field_gradient, samplerate=adwin_ramp_sampling_rate)
    parameters.gradient_field_coil_l1 = spilling_812_field_gradient
    parameters.gradient_field_coil_r2 = spilling_812_field_gradient
    t += spilling_812_coil_ramp_duration + 5 * ms
    
    # # Ramp gradient field to spilling gradient
    # Coil_L1.ramp(t, spilling_812_coil_ramp_duration, 0, spilling_812_field_gradient, adwin_ramp_sampling_rate)
    # Coil_R2.ramp(t, spilling_812_coil_ramp_duration, 0, spilling_812_field_gradient, adwin_ramp_sampling_rate)
    
    # t += spilling_812_coil_ramp_duration
    
    # Ramp tweezer power to spilling power
    Mixer_808_Tweezer.ramp(t, spilling_812_ramp_duration,
                       parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(tweezer_812_evap_end_power), parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(spilling_812_depth),
                       adwin_ramp_sampling_rate)
    
    # Wait for the spilling duration
    t += spilling_812_ramp_duration + spilling_812_hold_duration
    
    # Ramp tweezer power back to evaporation end power
    Mixer_808_Tweezer.ramp(t, spilling_812_ramp_duration,
                       parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(spilling_812_depth), parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(tweezer_812_evap_end_power),
                       adwin_ramp_sampling_rate)
    parameters.tweezer_812_power = tweezer_812_evap_end_power
    
    t += spilling_812_ramp_duration

    Coil_L1.customramp(t, spilling_812_coil_ramp_duration, quintic_smoothstep, spilling_812_field_gradient, initial_gradient_l1, samplerate=adwin_ramp_sampling_rate)
    Coil_R2.customramp(t, spilling_812_coil_ramp_duration, quintic_smoothstep, spilling_812_field_gradient, initial_gradient_r2, samplerate=adwin_ramp_sampling_rate)
    parameters.gradient_field_coil_l1 = initial_gradient_l1
    parameters.gradient_field_coil_r2 = initial_gradient_r2
    t += spilling_812_coil_ramp_duration + 5 * ms
    
    # # Ramp off field gradient
    # Coil_L1.ramp(t, spilling_812_coil_ramp_duration, spilling_812_field_gradient, 0, adwin_ramp_sampling_rate)
    # Coil_R2.ramp(t, spilling_812_coil_ramp_duration, spilling_812_field_gradient, 0, adwin_ramp_sampling_rate)
    
    # t += spilling_812_coil_ramp_duration
    
    # Turn off gradient field coils and disable PID
    # Coil_L1.set_PID(t, None, set_output=0)
    # Coil_R2.set_PID(t, None, set_output=0)
    # Switch_Coil_R2.go_low(t)
    # Switch_Coil_L1.go_low(t)
    
    if spilling_812_ramp_back_field:
        # Ramp magnetic field back to odt prep field
        Coil_R1_plus_L2.ramp(t, spilling_812_coil_ramp_duration,
                            parameters.offset_field,
                            odt_prep_coil23_transfer * shutoff,
                            adwin_ramp_sampling_rate, units='G')
        parameters.offset_field = odt_prep_coil23_transfer * shutoff
        
        t += spilling_812_coil_ramp_duration
    
    return t

# =============================================================================
# Block 24: TweezerModulation
# =============================================================================
def tweezer_modulation(t, parameters):
    
    Mixer_Tweezer.ramp(t,
                       tweezer_modulation_ramp_duration,
                       parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(parameters.tweezer_power),
                       parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(tweezer_modulation_power),
                       adwin_ramp_sampling_rate)
    parameters.tweezer_power = tweezer_modulation_power
    t += tweezer_modulation_ramp_duration
    
    if tweezer_modulation_hold_pid:
        Mixer_Tweezer.set_PID(t, None, set_output='last')
    
    Trap_Modulation_Rigol.set_channel(channel=1, waveform='SIN', freq=tweezer_modulation_frequency, amp=tweezer_modulation_amplitude, offset=0, output=True)
    Trap_Modulation_Rigol.set_burst(t, channel=1, ncycles=tweezer_modulation_cycles, trigger_source='EXT')
    t += tweezer_modulation_cycles / tweezer_modulation_frequency
    
    if tweezer_modulation_hold_pid:
        Mixer_Tweezer.set_PID(t, Photodiode_Tweezer_Gain50, set_output='last')
        Mixer_Tweezer.constant(t, parameters.tweezer_pd_gain50_unit_conversion.uW_to_base(parameters.tweezer_power))
    
    return t

def tweezer_812_modulation(t, parameters):

    Mixer_808_Tweezer.ramp(t,
                       tweezer_812_modulation_ramp_duration,
                       parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(parameters.tweezer_812_power),
                       parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(tweezer_812_modulation_power),
                       adwin_ramp_sampling_rate)
    parameters.tweezer_812_power = tweezer_812_modulation_power
    t += tweezer_812_modulation_ramp_duration
    
    if tweezer_812_modulation_hold_pid:
        Mixer_808_Tweezer.set_PID(t, None, set_output='last')
    
    Trap_Modulation_Rigol.set_channel(channel=2, waveform='SIN', freq=tweezer_812_modulation_frequency, amp=tweezer_812_modulation_amplitude, offset=0, output=True)
    Trap_Modulation_Rigol.set_burst(t, channel=2, ncycles=tweezer_812_modulation_cycles, trigger_source='EXT')
    t += tweezer_812_modulation_cycles / tweezer_812_modulation_frequency
    
    if tweezer_812_modulation_hold_pid:
        Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain50, set_output='last')
        Mixer_808_Tweezer.constant(t, parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(parameters.tweezer_812_power))
    
    return t

# =============================================================================
# Block 26: Spilling Imbalance
# =============================================================================
def spilling_imbalance(t, parameters):
    """Spilling with imbalanced tweezer for asymmetric preparation"""
    
    Switch_Coil_R2.go_high(t + spill_imb_start - 20*ms)
    Switch_Coil_L1.go_high(t + spill_imb_start - 20*ms)
    
    Coil_L1.ramp(t + spill_imb_start, spill_imb_coil_ramp, 0, spill_imb_coil_grad_l, adwin_ramp_sampling_rate)
    Coil_R2.ramp(t + spill_imb_start, spill_imb_coil_ramp, 0, spill_imb_coil_grad_r, adwin_ramp_sampling_rate)
    
    Coil_R1_plus_L2.ramp(t + spill_imb_start - 20*ms, spill_imb_coil_ramp,
                         parameters.offset_field,
                         spill_imb_coil_field * shutoff,
                         adwin_ramp_sampling_rate, units='G')
    parameters.offset_field = spill_imb_coil_field * shutoff
    
    spill_start = t + spill_imb_start + spill_imb_coil_ramp
    Mixer_Tweezer.ramp(spill_start, spill_imb_tweezer_ramp,
                       tweezer_evap_end, spill_imb_tweezer_depth,
                       adwin_ramp_sampling_rate)
    
    ramp_back_start = spill_start + spill_imb_tweezer_ramp + spill_imb_hold
    Mixer_Tweezer.ramp(ramp_back_start, spill_imb_tweezer_ramp,
                       spill_imb_tweezer_depth, tweezer_evap_end,
                       adwin_ramp_sampling_rate)
    
    grad_off_start = ramp_back_start + spill_imb_tweezer_ramp
    Coil_L1.ramp(grad_off_start, spill_imb_coil_ramp, spill_imb_coil_grad_l, 0, adwin_ramp_sampling_rate)
    Coil_R2.ramp(grad_off_start, spill_imb_coil_ramp, spill_imb_coil_grad_r, 0, adwin_ramp_sampling_rate)
    
    # Letzte Aktion: Coil ramps enden
    return grad_off_start + spill_imb_coil_ramp


# =============================================================================
# Block 32: 808 Modulation
# =============================================================================
def modulation_808(t, parameters):
    """808nm Tweezer modulation for parametric excitation"""
    
    DOUT_Channel29.trigger(t + tw808_mod_start, 0.02*ms)
    
    # Sinusoidal modulation on Mixer_808_Tweezer
    # modulation_depth = tw808_mod_depth, period = tw808_mod_period
    
    # Letzte Aktion: DOUT_Channel29 trigger
    return t + tw808_mod_start + 0.02*ms

# =============================================================================
# Block 34: Tunnelling
# =============================================================================
def tunnelling(t, parameters):
    """Tunnelling dynamics sequence for studying inter-site tunnelling"""
    
    Shutter_808.go_high(t + tunnel_start)
    
    Mixer_808_Tweezer.ramp(t + tunnel_start, tunnel_ramp,
                           tw808_evap_end, tunnel_power_808, adwin_ramp_sampling_rate)
    
    Mixer_Tweezer.ramp(t + tunnel_start, tunnel_ramp,
                       tweezer_evap_end, tunnel_power_1064, adwin_ramp_sampling_rate)
    
    Mixer_808_Tweezer.ramp(t + tunnel_start + tunnel_ramp + tunnel_time, tunnel_ramp,
                           tunnel_power_808, tw808_evap_end, adwin_ramp_sampling_rate)
    Mixer_Tweezer.ramp(t + tunnel_start + tunnel_ramp + tunnel_time, tunnel_ramp,
                       tunnel_power_1064, tweezer_evap_end, adwin_ramp_sampling_rate)
    
    Coil_R1_plus_L2.ramp(t + tunnel_start - 10*ms, 10*ms,
                         parameters.offset_field,
                         tunnel_coil_field * shutoff,
                         adwin_ramp_sampling_rate, units='G')
    
    Coil_L1.ramp(t + tunnel_start, tunnel_ramp, 0, tunnel_coil_grad, adwin_ramp_sampling_rate)
    Coil_R2.ramp(t + tunnel_start, tunnel_ramp, 0, tunnel_coil_grad, adwin_ramp_sampling_rate)
    
    # Letzte Aktion: Tweezer ramps back enden
    return t + tunnel_start + tunnel_ramp + tunnel_time + tunnel_ramp

# =============================================================================
# Block 35: Vacuum meas
# =============================================================================
def vacuum_measurement(t, parameters):
    """Vacuum lifetime measurement sequence"""
    
    Mixer_Tweezer.constant(t, tweezer_evap_end)
    Mixer_808_Tweezer.constant(t, tw808_evap_end)
    Coil_R1_plus_L2.constant(t, spill1_coil_field * shutoff, units='G')
    
    # Alle Aktionen bei t - keine Zeitfortschritt
    return t

# =============================================================================
# Block 36: Microwave
# =============================================================================
def microwave(t, parameters):
    """Microwave pulse sequence for spin manipulation"""
    
    # Coil_R1_plus_L2.ramp(t - 30*ms, 10*ms,
    #                      parameters.offset_field,
    #                      mw_transition_offset_field * shutoff,
    #                      adwin_ramp_sampling_rate, units='G')

    if mw_transition_offset_field != parameters.offset_field:
        Coil_L1.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                     flashing_magnetic_field_ramp_duration, 
                     quintic_smoothstep,
                     odt_prep_gradient_coil_l1, 
                     flashing_magnetic_field_gradient_coil_l1, 
                     samplerate = adwin_ramp_sampling_rate)
        Coil_R2.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                     flashing_magnetic_field_ramp_duration,
                     quintic_smoothstep,
                     odt_prep_gradient_coil_r2,
                     flashing_magnetic_field_gradient_coil_r2,
                     samplerate = adwin_ramp_sampling_rate)
        Coil_R1_plus_L2.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                            flashing_magnetic_field_ramp_duration,
                            quintic_smoothstep,
                            parameters.offset_field,
                            mw_transition_offset_field * shutoff,
                            samplerate = adwin_ramp_sampling_rate, units='G')
        parameters.offset_field = mw_transition_offset_field * shutoff

    # Coil_R1_plus_L2.customramp(t - 70*ms, 50*ms,
    #                      quintic_smoothstep,
    #                      parameters.offset_field,
    #                      mw_transition_offset_field * shutoff,
    #                      samplerate = adwin_ramp_sampling_rate, units='G')
    # parameters.offset_field = mw_transition_offset_field * shutoff
    
    Switch_Microwave.go_high(t)
    Switch_Microwave.go_low(t + mw_pulse_duration)
    #DOUT_Channel60.trigger(t + mw_start - 1*ms, mw_time + 2*ms)
    
    t += mw_pulse_duration
    
    
    # Coil_R1_plus_L2.ramp(t + mw_pulse_duration, 10*ms,
    #                      mw_transition_offset_field * shutoff,
    #                      odt_prep_coil23_transfer * shutoff,
    #                      adwin_ramp_sampling_rate, units='G')
    
    t += mw_hold_duration
    
    return t


def raman(t, parameters):
    """Raman pulse sequence for spin manipulation"""

    t_init = 200 * ms

    Switch_Raman.open(t_init)
    Mixer_Raman.set_PID(t_init, Photodiode_Raman, set_output=0)
    Mixer_Raman.constant(t_init+10*us, raman_power)
    
    Switch_Raman_Repumper.open(t_init)
    Mixer_Raman_Repumper.set_PID(t_init, Photodiode_Raman_Repumper, set_output=0)
    Mixer_Raman_Repumper.constant(t_init+10*us, raman_repump_power)
    
    if raman_transition_offset_field != parameters.offset_field:
        Coil_L1.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                     flashing_magnetic_field_ramp_duration, 
                     quintic_smoothstep,
                     odt_prep_gradient_coil_l1, 
                     flashing_magnetic_field_gradient_coil_l1, 
                     samplerate = adwin_ramp_sampling_rate)
        Coil_R2.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                     flashing_magnetic_field_ramp_duration,
                     quintic_smoothstep,
                     odt_prep_gradient_coil_r2,
                     flashing_magnetic_field_gradient_coil_r2,
                     samplerate = adwin_ramp_sampling_rate)
        Coil_R1_plus_L2.customramp(t - flashing_magnetic_field_ramp_duration - flashing_magnetic_field_ramp_hold_duration,
                            flashing_magnetic_field_ramp_duration,
                            quintic_smoothstep,
                            parameters.offset_field,
                            raman_transition_offset_field * shutoff,
                            samplerate = adwin_ramp_sampling_rate, units='G')
        parameters.offset_field = raman_transition_offset_field * shutoff

    
    Switch_Raman.close(t - 2*shutter_delay)
    Switch_Raman_Repumper.close(t - 2*shutter_delay)
    Mixer_Raman.set_PID(t - 2*shutter_delay, None, set_output="last")
    Mixer_Raman_Repumper.set_PID(t - 2*shutter_delay, None, set_output="last")

    Shutter_Raman.open(t - shutter_delay)

    #Raman_Pulse_Rigol.set_channel(channel=1, waveform='PULS', freq=1/(2*raman_pulse_duration), amp=5, phase=0.1, offset=2.5, impedance='INF')
    #Raman_Pulse_Rigol.set_channel(channel=2, waveform='PULS', freq=1/(2*raman_pulse_duration), amp=5, phase=0.1, offset=2.5, impedance='INF')

    #Raman_Pulse_Rigol.set_burst(t, channel=1, ncycles=1, trigger_source='EXT')
    #Raman_Pulse_Rigol.set_burst(t, channel=2, ncycles=1, trigger_source='EXT')
    Switch_Raman.open(t+raman_delay)
    Switch_Raman_Repumper.open(t)
    t += raman_pulse_duration
    Switch_Raman.close(t+raman_delay)
    Switch_Raman_Repumper.close(t)

    Shutter_Raman.close(t)

    Switch_Raman.open(t + shutter_delay)
    Switch_Raman_Repumper.open(t + shutter_delay)
    Mixer_Raman.set_PID(t + shutter_delay, None)
    Mixer_Raman_Repumper.set_PID(t + shutter_delay, None)
    Mixer_Raman.constant(t + shutter_delay, 9)
    Mixer_Raman_Repumper.constant(t + shutter_delay, 9)
    
    return t

