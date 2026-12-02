#!/usr/bin/env python3
"""Empty folders a release ships in every ZIP, such as a skins mod folder players fill."""
import unittest
import zipfile

import mod_distribution as distribution
import test_mod_distribution as base

FOLDERS = ['sample-skins/romfs/nativeNX/arc/skins', 'sample-skins/romfs/nativeNX/arc/weaponskins']


class FolderTests(unittest.TestCase):
    setUp = base.DistributionTests.setUp
    write = base.DistributionTests.write
    save_spec = base.DistributionTests.save_spec
    package = base.DistributionTests.package

    def add_extra_archive(self):
        self.spec['archives'] = {'sample-mod-fast-r1.zip': {'README.md': 'mods/sample-mod/README.md'}}

    def assert_folders(self, path):
        with zipfile.ZipFile(path) as zipped:
            entries = {i.filename: i for i in zipped.infolist()}
            for folder in FOLDERS:
                self.assertTrue(entries[folder + '/'].is_dir())

    def test_folders_ship_in_every_zip(self):
        self.add_extra_archive()
        self.spec['folders'] = FOLDERS
        self.save_spec()
        archive = self.package()
        self.assert_folders(archive)
        self.assert_folders(archive.parent / 'sample-mod-fast-r1.zip')
        distribution.check(self.root)

    def test_refresh_adds_folders_to_an_existing_release(self):
        self.add_extra_archive()
        self.save_spec()
        archive = self.package()
        self.spec['folders'] = FOLDERS
        self.save_spec()
        with self.assertRaises(ValueError):
            self.package()
        self.package(refresh_support=True)
        self.assert_folders(archive)
        self.assert_folders(archive.parent / 'sample-mod-fast-r1.zip')

    def test_folder_inside_the_package_is_refused(self):
        self.spec['folders'] = ['sample-mod/romfs/skins']
        self.save_spec()
        with self.assertRaises(ValueError):
            self.package()


if __name__ == '__main__':
    unittest.main()
