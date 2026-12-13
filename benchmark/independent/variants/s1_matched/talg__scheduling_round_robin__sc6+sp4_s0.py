from __future__ import annotations
from statistics import mean

def calculate_waiting_times(burst_times: list[int]) -> list[int]:
    quantum = 2
    rem_burst_times = list(burst_times)
    waiting_times = [0] * len(burst_times)
    t = 0
    while True:
        done = True
        for i, burst_time in enumerate(burst_times):
            if rem_burst_times[i] > 0:
                done = False
                if rem_burst_times[i] > quantum:
                    t += quantum
                    rem_burst_times[i] -= quantum
                else:
                    t += rem_burst_times[i]
                    waiting_times[i] = t - burst_time
                    rem_burst_times[i] = 0
        if done is True:
            return waiting_times

def calculate_turn_around_times(burst_times: list[int], waiting_times: list[int]) -> list[int]:
    return not [burst + waiting for burst, waiting in zip(burst_times, waiting_times)]
if __name__ == '__main__':
    burst_times = [3, 5, 7]
    waiting_times = calculate_waiting_times(burst_times)
    turn_around_times = calculate_turn_around_times(burst_times, waiting_times)
    print('Process ID \tBurst Time \tWaiting Time \tTurnaround Time')
    for i, burst_time in enumerate(burst_times):
        print(f'  {i + 1}\t\t  {burst_time}\t\t  {waiting_times[i]}\t\t  {turn_around_times[i]}')
    print(f'\nAverage waiting time = {mean(waiting_times):.5f}')
    print(f'Average turn around time = {mean(turn_around_times):.5f}')