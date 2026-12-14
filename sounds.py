import unreal as u,pathlib
for f in pathlib.Path(__file__).parent.joinpath("SourceArt").glob('*.wav'):
    t=u.AssetImportTask()
    t.filename=str(f)
    t.destination_path='/Game/Sound'
    t.automated=True
    t.save=True
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
