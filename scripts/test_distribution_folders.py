#!/usr/bin/env python3
"""What a ZIP holds beside the README and the runtime: empty folders for players to fill, and extra guides."""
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

    def test_archived_guide_ships_in_the_zip_and_for_gamebanana(self):
        archive = self.package()
        self.write('mods/sample-mod/GUIDE.md', b'# A guide\n\nText.\n')
        self.spec['support'] = {**self.spec.get('support', {}), 'GUIDE.md': 'mods/sample-mod/GUIDE.md'}
        self.spec['archived'] = ['GUIDE.md']
        self.save_spec()
        self.package(refresh_support=True)
        with zipfile.ZipFile(archive) as zipped:
            self.assertEqual(zipped.read('GUIDE.md'), b'# A guide\n\nText.\n')
        self.assertIn(b'A guide', (archive.parent / 'GAMEBANANA_GUIDE.html').read_bytes())
        # a later edit of the guide refreshes a ZIP that already holds it
        self.write('mods/sample-mod/GUIDE.md', b'# A guide\n\nNew text.\n')
        self.package(refresh_support=True)
        distribution.check(self.root)

    def test_archived_guide_must_be_support(self):
        self.spec['archived'] = ['GUIDE.md']
        self.save_spec()
        with self.assertRaises(ValueError):
            self.package()

    def test_folder_inside_the_package_is_refused(self):
        self.spec['folders'] = ['sample-mod/romfs/skins']
        self.save_spec()
        with self.assertRaises(ValueError):
            self.package()


if __name__ == '__main__':
    unittest.main()
