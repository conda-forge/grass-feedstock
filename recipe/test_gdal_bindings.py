"""Test GDAL Python bindings together with GRASS"""

import os

import grass.script as gs


def test_bindings_with_grass_libraries(tmp_path):
    """Check use of the bindings and the GRASS libraries in one process"""
    # Both load the GDAL library, so import them together.
    import grass.lib.vector  # noqa: F401
    from osgeo import gdal, gdal_array

    gdal.UseExceptions()
    project = tmp_path / "test"
    raster_file = tmp_path / "raster.tif"
    gs.create_project(project)
    with gs.setup.init(project, env=os.environ.copy()) as session:
        gs.run_command("g.region", rows=2, cols=3, env=session.env)
        gs.mapcalc("raster = 10 * row() + col()", env=session.env)
        gs.run_command(
            "r.out.gdal", input="raster", output=raster_file, env=session.env
        )
    array = gdal_array.LoadFile(str(raster_file))
    assert array.tolist() == [[11, 12, 13], [21, 22, 23]]


def test_tool_using_bindings(tmp_path):
    """Check v.import, which uses the bindings for GML in a different CRS"""
    source = tmp_path / "source"
    project = tmp_path / "project"
    points_file = tmp_path / "points.gml"
    gs.create_project(source, epsg="4326")
    with gs.setup.init(source, env=os.environ.copy()) as session:
        gs.write_command(
            "v.in.ascii",
            input="-",
            output="points",
            stdin="-78.66|35.73\n-78.67|35.74\n",
            env=session.env,
        )
        gs.run_command(
            "v.out.ogr",
            input="points",
            output=points_file,
            format="GML",
            env=session.env,
        )
    gs.create_project(project, epsg="3358")
    with gs.setup.init(project, env=os.environ.copy()) as session:
        gs.run_command("v.import", input=points_file, output="points", env=session.env)
        assert gs.vector_info_topo("points", env=session.env)["points"] == 2
