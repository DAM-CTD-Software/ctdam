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


def test_workflow_cnv_output(tmp_path, monkeypatch):
    # on copies of two real casts, so a wrong path can't touch the test data
    sources = tmp_path / "in"
    sources.mkdir()
    names = ["EMB295_14-1.cnv", "MSM140_1.cnv"]
    for name in names:
        (sources / name).write_bytes((cnv_path / name).read_bytes())
    settings = {"output_type": "cnv", "modules": {"airpressure": {}}}

    # one file per cast, named after its source
    process(
        sources,
        other_settings={**settings, "output_dir": tmp_path / "out"},
        use_multiprocessing=False,
    )
    assert sorted(file.name for file in (tmp_path / "out").iterdir()) == names
    for name in names:
        output = parse(tmp_path / "out" / name)
        assert output.access.size == parse(sources / name).access.size

    # one output_name can't hold several casts
    with pytest.raises(ValueError, match="output_name"):
        process(
            sources,
            other_settings={**settings, "output_dir": tmp_path / "named"},
            output_name="cast",
            use_multiprocessing=False,
        )
    assert not (tmp_path / "named").exists()

    # without output_dir the target would be the source file itself
    with pytest.raises(ValueError):
        Workflow(parse(sources / names[0]), settings)
    assert (sources / names[0]).read_bytes() == (
        cnv_path / names[0]
    ).read_bytes()

    # '.' is the working directory
    monkeypatch.chdir(tmp_path)
    Workflow(parse(sources / names[0]), {**settings, "output_dir": "."})
    assert (tmp_path / names[0]).exists()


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
    output = Workflow(ds, proc_settings).output
    # a failing gsw function is only logged, so check that all of them ran
    assert len(output.meta.provenance) == len(ds.meta.provenance) + 3
    assert "sigma_theta" in output.data_vars
    assert_different_np_array(
        output.sigma_theta.sel(sensor="primary"),
        output.sigma_theta.sel(sensor="secondary"),
        output,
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
