# P2_10 measured sample (real programs, 120 s subprocess cap)

Workers 3, loadavg start [6.84912109375, 8.22509765625, 6.39794921875], end [6.5224609375, 7.8388671875, 6.712890625]. t_pre = module load + tracing + v3 genome (everything before extract_temporal); t_ext = extract_temporal only. `timeout_in_extractor` means the 120 s cap hit after tracing finished (t_ext > 120 - t_pre, censored).

| dataset | q | path | rec L | rec U | status | wall s | t_pre s | t_ext s | steps C(U,2)L^2 |
|---|---|---|---|---|---|---|---|---|---|
| output_free_v6/v6test | 0.05 | sort_counting_sort__sc10_s1_p0.py | 55 | 1 | completed | 0.088 | 0.017 | 0.000 | 0 |
| output_free_v6/v6test | 0.25 | sort_heapsort__sc13_s2_p0.py | 95 | 2 | completed | 0.075 | 0.012 | 0.000 | 8.93e+03 |
| output_free_v6/v6test | 0.50 | math_statistics__sp-6_s0.py | 110 | 2 | completed | 0.063 | 0.009 | 0.000 | 1.2e+04 |
| output_free_v6/v6test | 0.75 | err_result_type__sp-7_s0.py | 165 | 4 | completed | 0.068 | 0.010 | 0.003 | 1.62e+05 |
| output_free_v6/v6test | 0.90 | parse_recursive_descent__sc2_s0_p0.py | 540 | 8 | completed | 0.216 | 0.014 | 0.139 | 8.15e+06 |
| output_free_v6/v6test | 0.97 | parse_recursive_descent__sp-3_s0.py | 615 | 9 | completed | 0.314 | 0.016 | 0.231 | 1.36e+07 |
| output_free_v6/v6test | 1.00 | parse_recursive_descent__sp-6_s2.py | 615 | 9 | completed | 0.31 | 0.014 | 0.232 | 1.36e+07 |
| output_free_v7/v6dev | 0.05 | sort_quicksort__sc11_s0_p0.py | 55 | 1 | completed | 0.065 | 0.008 | 0.000 | 0 |
| output_free_v7/v6dev | 0.25 | fsm_parser_state__sc1_s0_p0.py | 105 | 2 | completed | 0.069 | 0.010 | 0.000 | 1.09e+04 |
| output_free_v7/v6dev | 0.50 | err_circuit_breaker__sp-2_s0.py | 140 | 3 | completed | 0.071 | 0.012 | 0.002 | 5.84e+04 |
| output_free_v7/v6dev | 0.75 | api_event_bus__sp-4_s2.py | 190 | 7 | completed | 0.09 | 0.017 | 0.012 | 7.54e+05 |
| output_free_v7/v6dev | 0.90 | ds_stack_queue__sp-4_s2.py | 670 | 14 | completed | 0.755 | 0.026 | 0.667 | 4.08e+07 |
| output_free_v7/v6dev | 0.97 | sort_quicksort__sp-6_s0.py | 685 | 2 | completed | 0.144 | 0.025 | 0.013 | 4.69e+05 |
| output_free_v7/v6dev | 1.00 | sort_quicksort__sc6_s2_p0.py | 17125 | 2 | completed_not_ok | 0.09 |  |  | 2.93e+08 |
| output_free_v7/v6train | 0.05 | str_kmp_search__sp-7_s1.py | 55 | 1 | completed | 0.078 | 0.013 | 0.000 | 0 |
| output_free_v7/v6train | 0.25 | str_edit_distance__sp-4_s1.py | 110 | 2 | completed | 0.376 | 0.124 | 0.002 | 1.2e+04 |
| output_free_v7/v6train | 0.50 | str_kmp_search__sp-11_s0.py | 215 | 4 | completed | 0.113 | 0.020 | 0.006 | 2.76e+05 |
| output_free_v7/v6train | 0.75 | str_word_frequency__sc6_s0_p0.py | 300 | 5 | completed | 0.906 | 0.016 | 0.822 | 8.97e+05 |
| output_free_v7/v6train | 0.90 | sort_radix_sort__sc11_s0_p0.py | 350 | 2 | completed | 0.075 | 0.012 | 0.003 | 1.22e+05 |
| output_free_v7/v6train | 0.97 | sort_radix_sort__sc4_s1_p0.py | 400 | 3 | completed | 0.119 | 0.020 | 0.011 | 4.79e+05 |
| output_free_v7/v6train | 1.00 | str_edit_distance__sp-5_s0.py | 575 | 3 | completed | 0.395 | 0.125 | 0.022 | 9.9e+05 |
| output_free_v8/v8dev | 0.05 | math_collatz_length__sc1_s1_p0.py | 55 | 1 | completed | 0.066 | 0.013 | 0.000 | 0 |
| output_free_v8/v8dev | 0.25 | sort_cocktail_shaker_sort__sp-5_s0.py | 55 | 1 | completed | 0.091 | 0.017 | 0.000 | 0 |
| output_free_v8/v8dev | 0.50 | ds_circular_buffer__sp-2_s1.py | 110 | 2 | completed | 0.073 | 0.012 | 0.001 | 1.2e+04 |
| output_free_v8/v8dev | 0.75 | graph_has_eulerian_path__sc4_s1_p0.py | 235 | 3 | completed | 0.093 | 0.017 | 0.001 | 1.65e+05 |
| output_free_v8/v8dev | 0.90 | math_happy_number__sp-3_s0.py | 340 | 2 | completed | 0.102 | 0.020 | 0.004 | 1.15e+05 |
| output_free_v8/v8dev | 0.97 | math_nth_permutation__sp-2_s2.py | 425 | 3 | completed | 0.113 | 0.019 | 0.012 | 5.41e+05 |
| output_free_v8/v8dev | 1.00 | math_matrix_determinant__sp-5_s0.py | 605 | 3 | completed | 0.114 | 0.020 | 0.024 | 1.1e+06 |
| published/test | 0.05 | err_result_type__sp-10_s2.py | 0 | 0 | completed | 0.062 | 0.012 | 0.000 | 0 |
| published/test | 0.25 | graph_bfs_shortest_path__sp-9_s0.py | 45 | 4 | completed | 0.079 | 0.012 | 0.000 | 1.19e+04 |
| published/test | 0.50 | fsm_vending_machine__sc9_s1_p0.py | 150 | 12 | completed | 0.101 | 0.013 | 0.022 | 1.48e+06 |
| published/test | 0.75 | api_rate_limiter__sc3_s1_p0.py | 360 | 7 | completed | 0.123 | 0.016 | 0.045 | 2.71e+06 |
| published/test | 0.90 | math_statistics__sc9_s1_p0.py | 685 | 14 | completed | 1.063 | 0.020 | 0.951 | 4.26e+07 |
| published/test |  | ds_hash_table.py | 3325 | 75 | timeout_in_extractor | 120.004 | 0.107 |  | 3.07e+10 |
| published/test | 0.97 | ds_hash_table__sc9_s0_p0.py | 3330 | 21 | timeout_in_extractor | 120.005 | 0.105 |  | 2.33e+09 |
| published/test | 1.00 | ds_hash_table__sp-9_s2.py | 3330 | 21 | timeout_in_extractor | 120.005 | 0.107 |  | 2.33e+09 |
| published/test |  | ds_hash_table__sp-1_s0.py | 3330 | 21 | timeout_in_extractor | 120.005 | 0.077 |  | 2.33e+09 |
