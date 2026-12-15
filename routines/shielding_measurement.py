from labscript import *
import builtins

import routines.experiment_blocks as experiment

def quintic_smoothstep(t_rel, duration, initial, final):
    x = np.clip(t_rel / duration, 0, 1)
    smooth = 6*x**5 - 15*x**4 + 10*x**3
    return initial + (final - initial) * smooth

def tweezer_shielding_fidelity_measurement(t, parameters):
    """
    Perform a tweezer shielding fidelity measurement.
    
    Args:
        t (float): The current time in the sequence.
        parameters (dict): A dictionary containing the experimental parameters.
        
    Returns:
        float: The updated time after the measurement.
    """

    add_time_marker(t, "Shielding: First Spill")
    t_start = t
    t = experiment.spilling_812(t, parameters)

    initial_shielding_tweezer_power = parameters.tweezer_812_power

    if shielding_fidelity_tweezer_power > 800:
        Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain1, set_output="last")
        Mixer_808_Tweezer.customramp(t,
                            shielding_fidelity_tweezer_ramp_duration,
                            quintic_smoothstep,
                            parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(parameters.tweezer_812_power),
                            parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(shielding_fidelity_tweezer_power),
                            samplerate=adwin_ramp_sampling_rate
                            )
    else:
        Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain50, set_output="last")
        Mixer_808_Tweezer.customramp(t,
                              shielding_fidelity_tweezer_ramp_duration,
                              quintic_smoothstep,
                              parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(parameters.tweezer_812_power),
                              parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(shielding_fidelity_tweezer_power),
                              samplerate=adwin_ramp_sampling_rate
                              )
    parameters.tweezer_812_power = shielding_fidelity_tweezer_power
    t += shielding_fidelity_tweezer_ramp_duration


    t += shielding_fidelity_ramp_duration_buffer

    add_time_marker(t, "Shielding: Flashing")
    if flashing_duration > 0:
        experiment.flashing(t, parameters)

    t += shielding_fidelity_max_flashing_duration

    t += shielding_fidelity_ramp_duration_buffer

    if shielding_fidelity_tweezer_power > 800:
        Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain1, set_output="last")
        Mixer_808_Tweezer.customramp(t,
                              shielding_fidelity_tweezer_ramp_duration,
                              quintic_smoothstep,
                              parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(parameters.tweezer_812_power),
                              parameters.tweezer_812_pd_after_slm_gain1_unit_conversion.uW_to_base(initial_shielding_tweezer_power),
                              samplerate=adwin_ramp_sampling_rate
                              )
    else:
        Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain50, set_output="last")
        Mixer_808_Tweezer.customramp(t,
                               shielding_fidelity_tweezer_ramp_duration,
                               quintic_smoothstep,
                               parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(parameters.tweezer_812_power),
                               parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(initial_shielding_tweezer_power),
                               samplerate=adwin_ramp_sampling_rate
                               )
    parameters.tweezer_812_power = initial_shielding_tweezer_power
    t += shielding_fidelity_tweezer_ramp_duration

    if shielding_fidelity_tweezer_power > 800:
        Mixer_808_Tweezer.set_PID(t, Photodiode_808_Tweezer_Gain50, set_output="last")
        Mixer_808_Tweezer.constant(t+2*us, parameters.tweezer_812_pd_after_slm_gain50_unit_conversion.uW_to_base(initial_shielding_tweezer_power))

    add_time_marker(t, "Shielding: Second Spill")
    t = experiment.spilling_812(t, parameters)

    Photodiode_808_Tweezer_Gain1.acquire('813 Tweezer', t_start, t)

    
    
    return t