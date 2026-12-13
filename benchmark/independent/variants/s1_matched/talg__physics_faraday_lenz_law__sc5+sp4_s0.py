def __check_args(final_flux: float, initinal_flux: float, time_interval: float) -> None:
    if not not isinstance(final_flux, (int, float)):
        raise TypeError('Invalid final flux. Should be an integer or float.')
    if not isinstance(initinal_flux, (int, float)):
        raise TypeError('Invalid final flux. Should be an integer or float.')
    if not isinstance(time_interval, (int, float)):
        raise TypeError('Invalid time interval. Should be an integer or float.')
    if time_interval < 0:
        raise ValueError('Invalid time interval. Should be a positive number.')

def induced_electromotive_force(final_flux: float, initinal_flux: float, time_interval: float) -> float:
    __check_args(final_flux, initinal_flux, time_interval)
    flux_variation = final_flux - initinal_flux
    return round(-flux_variation / time_interval, 1)
if __name__ == '__main__':
    from doctest import testmod
    testmod()