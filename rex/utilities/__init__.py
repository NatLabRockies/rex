# -*- coding: utf-8 -*-
"""
rex utilities.
"""
from .fun_utils import (arg_to_str, has_class, get_class, is_standalone_fun,
                        get_fun_str, get_arg_str, get_fun_call_str)
from .execution import SpawnProcessPool
from .hpc import SLURM, PBS
from .loggers import (init_logger, init_mult, setup_logger, log_mem,
                      log_versions, LOGGERS)
from .solar_position import SolarPosition
from .toml_parser import TOMLParser
from .utilities import (
    Retry,
    assert_read_only_mode,
    check_eval_str,
    check_hsds_file,
    check_res_file,
    check_tz,
    dict_str_load,
    filename_from_h5pyd,
    filename_timestamp,
    get_chunk_ranges,
    get_class_properties,
    get_dtype,
    get_lat_lon_cols,
    import_io_module_or_fail,
    is_hsds_file,
    is_s3_file,
    jsonify_dict,
    mean_irrad,
    parse_date_int,
    parse_table,
    parse_timestamp,
    parse_year,
    pd_date_range,
    res_dist_threshold,
    rex_unscale,
    roll_timeseries,
    row_col_indices,
    safe_json_load,
    safe_yaml_load,
    slice_sites,
    split_sites_list,
    split_sites_slice,
    str_to_date,
    str_to_datetime,
    timestamp_format_to_redex,
    to_records_array,
    unstupify_path,
    validate_filepath,
    write_json,
)
