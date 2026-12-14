import pytest
from conftest import (
    assert_different_np_array,
    cnv_path,
    hex_path,
    psa_path,
    test_cnv,
    test_hex,
)

from ctdam.entry.functions import process
from ctdam.exceptions import BinnedDataError, MissingParameterError
from ctdam.parser.read_ctd_data import parse
from ctdam.proc.settings import IncompleteProcedureConfig
from ctdam.proc.workflow import Workflow


def test_empty_modules():
    ds = parse(test_cnv)
    with pytest.raises(IncompleteProcedureConfig):
        Workflow(
            ds,
            {
                "input": test_hex,
                "psa_directory": psa_path,
            },
            auto_run=True,
        )


@pytest.mark.long
def test_process_entry_function():
    # casts that fail (binned files, no pressure) are logged and None
    results = process(cnv_path, use_multiprocessing=False)
    processable = [
        file
        for file in cnv_path.glob("*.cnv")
        if not (ds := parse(file)).access.binned and "pressure" in ds
    ]
    processed = [ds for ds in results if ds is not None]
    assert len(processed) == len(processable)
    assert all(ds.access.binned for ds in processed)


def test_gsw_xarray_workflow_processing(ds):
    if not (
        "pressure" in ds.data_vars
        and "conductivity" in ds.data_vars
        and "temperature" in ds.data_vars
    ):
        pytest.skip()
    proc_settings = {
        "modules": {
            "SA_from_SP": {},
            "CT_from_t": {},
            "sigma0": {},
        }
    }
    ds = Workflow(ds, proc_settings).output
    assert "sigma_theta" in ds.data_vars
    assert_different_np_array(
        ds.sigma_theta.sel(sensor="primary"),
        ds.sigma_theta.sel(sensor="secondary"),
        ds,
    )


@pytest.mark.long
@pytest.mark.parametrize(
    "hex", [filename for filename in hex_path.glob("*.hex")]
)
def test_full_conversion_and_processing(hex, tmp_path):
    if hex.name.startswith(("SO308-2_005", "EMB379")):
        pytest.skip()
    proc_config = {
        "output_type": "ctd_data",
        "output_dir": tmp_path,
        "modules": {
            "cast_borders": {
                "cast_type": "down",
            },
            "wildedit_geomar": {},
            "wfilter": {},
            "airpressure": {},
            "celltm": {},
            "alignctd": {},
            "Fdelta": {},
            "deloop": {},
            "binavg": {},
        },
    }
    ds = parse(hex)
    try:
        workflow = Workflow(ds, proc_config, auto_run=True)
    except (MissingParameterError, BinnedDataError) as error:
        pytest.skip(
            f"Could not run workflow due to missing parameter: {error}"
        )
    num_of_proc_steps = len(proc_config["modules"]) + 1
    if "airpressure" not in workflow.output.meta.provenance.keys():
        num_of_proc_steps -= 1
    assert len(workflow.output.meta.provenance.keys()) == num_of_proc_steps
