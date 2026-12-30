# CHANGELOG

<!-- version list -->

## v3.0.2 (2026-12-30)

### Bug Fixes

- **qc**: Flag high flow meter readings as suspect instead of bad
  ([`a839a32`](https://github.com/DAM-CTD-Software/ctdam/commit/a839a321e64e2e069a3bd2650c3c8bd24c4ececb))


## v3.0.1 (2026-12-29)

### Bug Fixes

- Consistent handling of sigma-theta throughout the package
  ([`21e2cba`](https://github.com/DAM-CTD-Software/ctdam/commit/21e2cbae9cab4b9b61da9e11e3a8c4bca5010f59))

- Use UTC throughout the package
  ([`e78bf4c`](https://github.com/DAM-CTD-Software/ctdam/commit/e78bf4c35ba83ca87504463455e89a3bcd78df3b))

- **parser**: Consistently set Sea-Birds bad flag on export
  ([`8af3b01`](https://github.com/DAM-CTD-Software/ctdam/commit/8af3b0151b98e058d12075ee54f79c7dcad597ee))

- **parser**: Do not overwrite the source cnv file
  ([`94c2475`](https://github.com/DAM-CTD-Software/ctdam/commit/94c247518d60f44ef9dce69aea48b14f26bea7a6))

- **parser**: Parameter mapping corrections
  ([`f84f5af`](https://github.com/DAM-CTD-Software/ctdam/commit/f84f5afa094b2d0dd6a9178f46cd955847d26bc4))

- **parser**: Use umol/kg in TOB oxygen conversion
  ([`f469df7`](https://github.com/DAM-CTD-Software/ctdam/commit/f469df742053a7730434a64c4345eb718feeb085))

- **proc**: Alignctd shifted in the wrong direction
  ([`e5eca7e`](https://github.com/DAM-CTD-Software/ctdam/commit/e5eca7e4404da5319d7d80f80c64978510ce42d4))

- **proc**: Correct PAR name
  ([`1f82d2f`](https://github.com/DAM-CTD-Software/ctdam/commit/1f82d2fa4b1b04d13e4e2bcc418f0b0a05d0f447))

- **proc**: Do not run wildedit on light sensors
  ([`d336dc2`](https://github.com/DAM-CTD-Software/ctdam/commit/d336dc242ba2d18cf6992db07be7deda9ec96909))

- **proc**: Lower wildedit std2 default to have an effect
  ([`68257d6`](https://github.com/DAM-CTD-Software/ctdam/commit/68257d638e9b15f9aef6ad28b5cde162e54caca1))

- **proc**: Only use good data points in wildedit statistics calculation
  ([`f6f0bc5`](https://github.com/DAM-CTD-Software/ctdam/commit/f6f0bc509b6cbf6d80cb1c270c8a2613713dd54e))

- **proc**: Raise an error when one new name given during batch processing
  ([`90beadc`](https://github.com/DAM-CTD-Software/ctdam/commit/90beadc6048b6290ffd21a70b4cc6e962d9760e7))

- **proc**: Rerunning gsw modules updates variables with the same standard name
  ([`2fb865d`](https://github.com/DAM-CTD-Software/ctdam/commit/2fb865d107224d9ad795389dcd93b0f0326fbf6f))

- **proc**: Use conversion reference pressure in air pressure correction
  ([`f4abdd7`](https://github.com/DAM-CTD-Software/ctdam/commit/f4abdd79101fe64be0ea3192447cf70eca69b885))

- **proc**: Wildedit does not operate on binned data
  ([`bd015f7`](https://github.com/DAM-CTD-Software/ctdam/commit/bd015f7a4af89ca0b99bc48eed2f2ccf4e5bacd9))

- **proc**: Wildedit flags single value steps of coarse signals
  ([`81cc9a9`](https://github.com/DAM-CTD-Software/ctdam/commit/81cc9a9a197b3ac653b5845d7bceea08b2583b08))

- **proc**: Wildedit leaves constant signals unflagged
  ([`3f9452d`](https://github.com/DAM-CTD-Software/ctdam/commit/3f9452dc78a40b46073194b1c503fffe8fb70eee))

- **proc**: Wildedit outliers in dual sensors correctly reach the scan flag
  ([`e951ff0`](https://github.com/DAM-CTD-Software/ctdam/commit/e951ff07f521a418c033044cca359c06f00af54b))

- **proc**: Wrong default path replaced by explicit path
  ([`e3a4db7`](https://github.com/DAM-CTD-Software/ctdam/commit/e3a4db70718714e22c4b0ec5204f8e14f1a8df78))

### Refactoring

- **conv**: Collect all oxygen conversion to umol/kg in one place
  ([`3d0170a`](https://github.com/DAM-CTD-Software/ctdam/commit/3d0170ae115b02abdca0909ce6bd82303f3b5753))

- **conv**: Consolidate oxygen solubility conversion
  ([`5accde3`](https://github.com/DAM-CTD-Software/ctdam/commit/5accde3011abaca567ea58613e495699248f3791))


## v3.0.0 (2026-12-17)

### Bug Fixes

- **conv**: Downcast ends at the deepest point
  ([`593c114`](https://github.com/DAM-CTD-Software/ctdam/commit/593c114afb34bf157f6928a6c3478c7174ab8ea0))

- **conv**: Handling nan gaps in smoothing
  ([`e5e0b76`](https://github.com/DAM-CTD-Software/ctdam/commit/e5e0b76e0becf318d67da854a9af17d200828a4c))

- **conv**: Sophisticated bottom and end detection
  ([`e3fd426`](https://github.com/DAM-CTD-Software/ctdam/commit/e3fd426752263c1ccdff5488da4e077f0de9c7c0))

- **entry**: Skip failed casts with and without multiprocessing
  ([`d93c237`](https://github.com/DAM-CTD-Software/ctdam/commit/d93c237db923787f4ec8569a843017090633fff9))

- **parser**: .TOB file parsing time as coordinate instead of dimension
  ([`b55c768`](https://github.com/DAM-CTD-Software/ctdam/commit/b55c768a1024bfb258fa739a9f1e4e753364cb9e))

- **proc**: Binning raises clear errors instead of returning unbinned data
  ([`610bc1a`](https://github.com/DAM-CTD-Software/ctdam/commit/610bc1a8fa28246d13564cc8bc50908ef20bd217))

- **proc**: Celltm refuses binned data
  ([`69ec8e2`](https://github.com/DAM-CTD-Software/ctdam/commit/69ec8e26a2950e08b307fd47f9c934d3e674b02a))

- **proc**: Clear and consistent missing module name handling
  ([`6163309`](https://github.com/DAM-CTD-Software/ctdam/commit/6163309695938b82522bcf5ebdfffee4b62de686))

- **proc**: Correctly handle missing values in celltm
  ([`174554a`](https://github.com/DAM-CTD-Software/ctdam/commit/174554aa247a5e0ae6777c9f66bcf51c52959f34))

- **proc**: Handle multiple cast_borders
  ([`8a531e9`](https://github.com/DAM-CTD-Software/ctdam/commit/8a531e9b66182415ea3a157e2127cf0fedbf3b99))

- **proc**: Ingnore NaNs in wfilter instead of setting to 0
  ([`cdb7f28`](https://github.com/DAM-CTD-Software/ctdam/commit/cdb7f28b4808e725f44bc32bb1e1d95489ec8371))

- **proc**: Processing functions consistently return new datasets
  ([`450b6f1`](https://github.com/DAM-CTD-Software/ctdam/commit/450b6f13946958bd5ec41d2613e117c09d7b99f2))

- **proc**: Skip instruments with missing default parameters in celltm
  ([`1109426`](https://github.com/DAM-CTD-Software/ctdam/commit/11094269d00789b874aed1125ada7880dbd671e4))

- **proc**: Use correct bottle module name
  ([`19c0582`](https://github.com/DAM-CTD-Software/ctdam/commit/19c0582b3c9ad51a57f44bc6df5f600200e2fa1e))

- **proc**: Use correct default names
  ([`a422347`](https://github.com/DAM-CTD-Software/ctdam/commit/a4223471280f4fdf2f8aa42e23ae99fdc8a0045a))

- **proc**: Use the correct time constant in celltm
  ([`93770de`](https://github.com/DAM-CTD-Software/ctdam/commit/93770deefaf10c9507dfc5b1aa6186b8a3ebbb11))

- **proc**: Wfilter setting handling
  ([`003894c`](https://github.com/DAM-CTD-Software/ctdam/commit/003894c47b963b517d540ee6a4eff8c0ef1cbcab))

- **proc**: Wfilter shifted data in time due to non-centered window
  ([`563c456`](https://github.com/DAM-CTD-Software/ctdam/commit/563c45689709a631f18ab868685eb210fddfc1f9))

- **proc**: Workflow accessor no longer keeps the modules of its first call
  ([`545f39e`](https://github.com/DAM-CTD-Software/ctdam/commit/545f39e4a6007187bdad2ec97e3e6b8f916422c1))

### Documentation

- **proc**: Updated processing usage description to always re-assign datasets
  ([`b3e50d0`](https://github.com/DAM-CTD-Software/ctdam/commit/b3e50d0f9d8fc154aa07846543b93d3f29954151))

### Features

- **parser**: Calculate descent rate upon parsing
  ([`3e4587b`](https://github.com/DAM-CTD-Software/ctdam/commit/3e4587be335df234a389243ea9c50c2f54b7cf07))

- **proc**: Binning differentiates and handles up- and downcast
  ([`3f8809a`](https://github.com/DAM-CTD-Software/ctdam/commit/3f8809abb78ca64749403d8cfde575f26727a8d7))

- **proc**: Consolidated loop removal methods
  ([`51ca03f`](https://github.com/DAM-CTD-Software/ctdam/commit/51ca03f00beb4b26d1008876b6cc64e8c4b4b827))

- **proc**: Correct loop removal on upcast data
  ([`f9906c5`](https://github.com/DAM-CTD-Software/ctdam/commit/f9906c5981732903b655305c5270778897130af2))

- **proc**: Recompute salinity and oxygen after celltm correction
  ([`5afe47c`](https://github.com/DAM-CTD-Software/ctdam/commit/5afe47c5eb3e125bb8f588df7b9e46f29a356f32))

- **proc**: Using morison et al. for improved celltm correction
  ([`3d988c3`](https://github.com/DAM-CTD-Software/ctdam/commit/3d988c3e8c6f483a8b0e3d7bac2e109bea19c5c3))

### Refactoring

- **conv**: General filtering function for windowed smoothing and derivatives
  ([`4870274`](https://github.com/DAM-CTD-Software/ctdam/commit/487027497d57f842b56f26d104ba052b1e1e0155))

- **conv**: Using savgol helper function with sample interval in cast_borders
  ([`76d5d0a`](https://github.com/DAM-CTD-Software/ctdam/commit/76d5d0aec3d6cbadb6650e4c5b3a7774933f1f0f))

### Testing

- Consistently write temporary files to tmp_path
  ([`ae67343`](https://github.com/DAM-CTD-Software/ctdam/commit/ae67343419133c0ddb6553b3628b5aad86252e56))

- **proc**: Removed unused linear interpolation test
  ([`949d171`](https://github.com/DAM-CTD-Software/ctdam/commit/949d1714a40bd7d9f0264f7c0ec91c24e666f19c))


## v2.20.0 (2026-12-09)

### Bug Fixes

- Renamed unspecific 'density' to correct 'sigma_theta'
  ([`8d86a65`](https://github.com/DAM-CTD-Software/ctdam/commit/8d86a655260ec3cc1bff51300fa2524c8541b2a2))

- **parser**: Consistent usage of path accessor method
  ([`f2cb8a0`](https://github.com/DAM-CTD-Software/ctdam/commit/f2cb8a0083c57d104dcbd81578cee9572f93cb0d))

- **qc**: Hide noisy qartod warning when config is missing
  ([`b8fa752`](https://github.com/DAM-CTD-Software/ctdam/commit/b8fa7521f4255e59e69620bfb15379a52b811fa7))

### Chores

- **deps**: Add IOOS QARTOD dependency
  ([`16253da`](https://github.com/DAM-CTD-Software/ctdam/commit/16253daa085dfde1225f245942e7491dbc577d0a))

### Continuous Integration

- HDF5 C library for h5py which is missing a 3.15 prebuilt wheel
  ([`96c5ccb`](https://github.com/DAM-CTD-Software/ctdam/commit/96c5ccb6d08cefd44b0c0483f2b4bb9e4889b87d))

### Documentation

- Qc page and readme example
  ([`b79ac9a`](https://github.com/DAM-CTD-Software/ctdam/commit/b79ac9aa27865e485fa2da5a61235cb60b659b0f))

### Features

- Option to export qartod details in Casts
  ([`d03796a`](https://github.com/DAM-CTD-Software/ctdam/commit/d03796af2b3322b25a54d25ad67d6f8c83ad1aa1))

- **qc**: Add the option to perform manual flagging
  ([`6344d7d`](https://github.com/DAM-CTD-Software/ctdam/commit/6344d7db64708c1b027d8cb5c5cc9fb4cf75a45e))

- **qc**: Check time and position metadata
  ([`28801d8`](https://github.com/DAM-CTD-Software/ctdam/commit/28801d8cfc4055fb1b9b41d80bcdf3cad08d5d03))

- **qc**: Custom sensor_agreement test to work inside qartod workflow
  ([`a904d92`](https://github.com/DAM-CTD-Software/ctdam/commit/a904d923b2b7c6c5d616488c2c64554c3ae11783))

- **qc**: Replaced spike and range checks with full qartod workflow
  ([`f269c29`](https://github.com/DAM-CTD-Software/ctdam/commit/f269c2912b2327d7a895ecda152dce41cf791688))

### Refactoring

- **parser**: Update qc calls in parsing code to qartod
  ([`f132958`](https://github.com/DAM-CTD-Software/ctdam/commit/f132958b43e6efd11bcc0918479103dcf529ed3f))

### Testing

- **qc**: Consolidate qartod tests into fewer, broader tests
  ([`7c8e7f8`](https://github.com/DAM-CTD-Software/ctdam/commit/7c8e7f8e3557d4d2c7e7b91b23781e5ea5c9e89b))

- **qc**: Station metadata qc tests
  ([`ed8ddd7`](https://github.com/DAM-CTD-Software/ctdam/commit/ed8ddd7723330685ae7113c666d288e64e995956))

- **qc**: Update tests to follow qc changes
  ([`cb755d7`](https://github.com/DAM-CTD-Software/ctdam/commit/cb755d7ab4377fcd9dd783b58edcd4efd51cd6f4))


## v2.19.1 (2026-12-04)

### Bug Fixes

- **entry**: Make sure to delete hex2py processing info after usage
  ([`04ad103`](https://github.com/DAM-CTD-Software/ctdam/commit/04ad103b29f293ebe0d39f2443e377a24f77e37c))

- **entry**: Missing simple downcast selection option in Casts
  ([`5afea98`](https://github.com/DAM-CTD-Software/ctdam/commit/5afea9852719cca7855e725613000ee7461b5bd2))

- **entry**: Save path check via custom accessor
  ([`daa75d7`](https://github.com/DAM-CTD-Software/ctdam/commit/daa75d70d0713419e32ce42646f90a7d3d3c6641))

- **parser**: Enforce underscore as syntax character for provenance metadata
  ([`32dc209`](https://github.com/DAM-CTD-Software/ctdam/commit/32dc2090485ffb6621d8f9fd1b6f3be0402f1a63))

- **parser**: Stop dropping 'False' values in provenance metadata
  ([`608f308`](https://github.com/DAM-CTD-Software/ctdam/commit/608f308615a9fc09e9dcaeedbb0d56b8e74d780f))

- **proc**: Main and internal name of outlier detection is 'wildedit'
  ([`c9e23a0`](https://github.com/DAM-CTD-Software/ctdam/commit/c9e23a0817ffdd74bd2dd3cb8169dcb956206c4c))

- **proc**: Remove surface bin when values are obviously spiky
  ([`f2e884d`](https://github.com/DAM-CTD-Software/ctdam/commit/f2e884dd07195bef6b60e62969edfc3ec5b1dcf2))


## v2.19.0 (2026-12-02)

### Bug Fixes

- Also display 0s in cast_borders metadata
  ([`f518fa8`](https://github.com/DAM-CTD-Software/ctdam/commit/f518fa899744be036fb3464a1ba34b47e592c387))

- Hide noise during conversion
  ([`c520041`](https://github.com/DAM-CTD-Software/ctdam/commit/c52004125b315e5df1d3ad5dece55f54a5ab2220))

### Documentation

- Fixed changelog generation and recreated missing changelog
  ([`4865553`](https://github.com/DAM-CTD-Software/ctdam/commit/48655534b11b558e7f20fdfe08e3e352f6673722))

- Fixed link to contributing information inside README
  ([`ef5a0b1`](https://github.com/DAM-CTD-Software/ctdam/commit/ef5a0b172844be093a777ee60faa61a5bb20eeff))

### Features

- Streamlined cast_border calling over all access levels
  ([`9c377f7`](https://github.com/DAM-CTD-Software/ctdam/commit/9c377f7a4a824167fbe4eb9e376a40e8c9e42f6b))

- **conv**: Added different cast types modi
  ([`3ed77b3`](https://github.com/DAM-CTD-Software/ctdam/commit/3ed77b32015fc0ee11f13d37fb52d977ea947803))

### Testing

- Updated to concur to new cast_borders interface
  ([`fa78b8b`](https://github.com/DAM-CTD-Software/ctdam/commit/fa78b8b6c00ccd2dda38715c7d3053ae52011cd8))


## v2.18.0 (2026-11-26)

### Bug Fixes

- **conv**: Fix altimeter conversion and remove unused parameter from oxygen conv function
  ([`98bfeb3`](https://github.com/DAM-CTD-Software/ctdam/commit/98bfeb349de308280c7cda6ab24ccdad81064bfe))

- **qc**: Apply flow flags only to matching sensor channels
  ([`93a040e`](https://github.com/DAM-CTD-Software/ctdam/commit/93a040e89e6852ce14fb6472ff2cc6ef40e432cc))

- **qc**: Fix sensor pointing at wrong QC when flattening datasets
  ([`a5dc135`](https://github.com/DAM-CTD-Software/ctdam/commit/a5dc135a67783ed6d12b551e289679b0b552a82b))

- **test**: Fix a flow meter test now requiring specific model for oxygen
  ([`26ed787`](https://github.com/DAM-CTD-Software/ctdam/commit/26ed787e53186476423127e02c878ee87efd4ca2))

### Features

- **gui**: Add signals when saving for use in the client
  ([`830d7e6`](https://github.com/DAM-CTD-Software/ctdam/commit/830d7e62b3c53ba2406026feb7ac84810eb18836))

## v2.17.0 (2026-11-25)

### Bug Fixes

- **cli**: Remove unsupported embed_contents option from vis command
  ([`58271e5`](https://github.com/DAM-CTD-Software/ctdam/commit/58271e513e81c1a8400e9c57884e71fcf5eaf30b))

- **entry**: Added option to create workflow toml from scratch
  ([`ab61a68`](https://github.com/DAM-CTD-Software/ctdam/commit/ab61a68a8413583aba085abea537e95a12cff09c))

- **entry**: Automatically start a new workflow if template is missing
  ([`f2fcd93`](https://github.com/DAM-CTD-Software/ctdam/commit/f2fcd93f5f8618949b7f3d334279ea1af635e1f0))

- **entry**: Fix the hardcoded path to the processing template
  ([`d99bf9b`](https://github.com/DAM-CTD-Software/ctdam/commit/d99bf9b33e3a85c6e4c1c9f2eecffcdc4b864136))

- **entry**: Format output_colums as multiline array in new workflow
  ([`911c951`](https://github.com/DAM-CTD-Software/ctdam/commit/911c9510f98c13181c592c14b572e4d1dc0aaf3c))

- **entry**: Separate save update and save as options in gui
  ([`45655a7`](https://github.com/DAM-CTD-Software/ctdam/commit/45655a791738f7591bfcf3e9f031a73ff548a0e0))

- **vis**: Fix time/pressure toggle and use elapsed time on x-axis
  ([`74efa50`](https://github.com/DAM-CTD-Software/ctdam/commit/74efa50fbcb3260b68116168f8445b6724a45619))

- **vis**: Remove unsupported embed_contents option
  ([`8635fc6`](https://github.com/DAM-CTD-Software/ctdam/commit/8635fc6dad773bed643e998772ef9076cb7b3036))

### Code Style

- **entry**: Ruff format
  ([`6c834f3`](https://github.com/DAM-CTD-Software/ctdam/commit/6c834f3b2a21782fa978cf8cef6ba5c1ae10bbcd))

- **vis**: Ruff format
  ([`b82f87c`](https://github.com/DAM-CTD-Software/ctdam/commit/b82f87cb962a981804ccf55aeade83adaf1b1d3a))

### Features

- **vis**: Add dark mode toggle for visualize
  ([`50944cf`](https://github.com/DAM-CTD-Software/ctdam/commit/50944cf68c22f894bc3ada868e713a86d5168752))

## v2.16.1 (2026-11-23)

### Bug Fixes

- **parser**: Added time again, as tests were failing
  ([`356f5d7`](https://github.com/DAM-CTD-Software/ctdam/commit/356f5d7973cf66da6bdded4df7457b2b6cf4bb37))

### Documentation

- Earlier link to interactive notebook in README
  ([`016775c`](https://github.com/DAM-CTD-Software/ctdam/commit/016775c810dcca702a0dad3faa8be830a88fa0a8))

- Extended supported file type information
  ([`3bebb57`](https://github.com/DAM-CTD-Software/ctdam/commit/3bebb57e99a453f54249bbea8ba12fcdc03ec128))

- Fix relative image link resolving in docs
  ([`0f9b2bd`](https://github.com/DAM-CTD-Software/ctdam/commit/0f9b2bd95ac35ad68eebcd0ebc120d54839e4126))

- Software overview image in README
  ([`a119452`](https://github.com/DAM-CTD-Software/ctdam/commit/a119452c70e752f025a615799d05890792d49ae3))

- Use svg instead of pdf as image source
  ([`ff7e30a`](https://github.com/DAM-CTD-Software/ctdam/commit/ff7e30a1b043d075a260f287daf990a5d35e6d64))

## v2.16.0 (2026-11-11)

### Bug Fixes

- **parser**: Save .SRD sensor metadata as json
  ([`172754d`](https://github.com/DAM-CTD-Software/ctdam/commit/172754d02a620be56358596402099ac7052c9017))

### Features

- **parser**: Added parser, test and test file for srd reading
  ([`2c07695`](https://github.com/DAM-CTD-Software/ctdam/commit/2c07695e5b9b92cb42537d13d03e3519ec5847bb))

## v2.15.2 (2026-10-23)

### Bug Fixes

- **entry**: Anomalous_data can be either a path or a xr.Dataset
  ([`5e4f53a`](https://github.com/DAM-CTD-Software/ctdam/commit/5e4f53a8ceb5a5266c63e21ba609c4d1250b04e4))

- **entry**: Catch empty paths in export of Casts files
  ([`43304b2`](https://github.com/DAM-CTD-Software/ctdam/commit/43304b22a47473f17b99f70ad93c6423243f69bb))

- **parser**: Wrong processing module name
  ([`29a5d0c`](https://github.com/DAM-CTD-Software/ctdam/commit/29a5d0c3c934a5f7e56adcdff31e61ae41b9c2d3))

## v2.15.1 (2026-10-23)

### Bug Fixes

- **parser**: Correctly parse conductivity when unit is different
  ([`3c3f8cc`](https://github.com/DAM-CTD-Software/ctdam/commit/3c3f8cc2b98647e14ea9e6a3fca8c2e17786e315))

- **parser**: Input checks for oxygen uncertainty
  ([`dd6bd02`](https://github.com/DAM-CTD-Software/ctdam/commit/dd6bd022e5edc8b6716e14048215426663df26a6))

- **parser**: Pyro_oxygen variable oxygen as a second variable and metadata for model
  ([`88e3b80`](https://github.com/DAM-CTD-Software/ctdam/commit/88e3b800617ecdbb1b8f4db484a9a196db0d2c0a))

### Testing

- **parser**: Update oxygen sensor and uncertainty tests
  ([`afe0510`](https://github.com/DAM-CTD-Software/ctdam/commit/afe0510b90d01086ab1f937cfc3407ed34254d1a))

## v2.15.0 (2026-10-21)

### Bug Fixes

- **entry**: Output parsing in cast collections
  ([`3162246`](https://github.com/DAM-CTD-Software/ctdam/commit/31622468937c59297f8b51ab07eea0f36c7a6013))

- **entry**: Path handling bug
  ([`04e17e2`](https://github.com/DAM-CTD-Software/ctdam/commit/04e17e2448e978d82b29d1e80914aa999c0e08ab))

- **entry**: Re-assign datasets instead of returning during processing
  ([`af1d427`](https://github.com/DAM-CTD-Software/ctdam/commit/af1d427d178a719ff982c1dcdd04b52ef064a900))

- **parser**: Also give out the bin variable on cnv export
  ([`e0240e4`](https://github.com/DAM-CTD-Software/ctdam/commit/e0240e4f44c09092d5f7f862abbce38e3c5fd9e9))

- **parser**: Correct attribute look-up
  ([`8439db3`](https://github.com/DAM-CTD-Software/ctdam/commit/8439db321bc89d36e327a69cce46781068374b50))

- **parser**: Filter unsupported columns before cnv export
  ([`8ef25be`](https://github.com/DAM-CTD-Software/ctdam/commit/8ef25be561f3c0620dba0ccdbc55711f19b1dbcd))

- **parser**: Fix integer sample rates and avoid exporting scan as bin coordinate
  ([`6cade8a`](https://github.com/DAM-CTD-Software/ctdam/commit/6cade8a9314adfde426df1405c4b5934289a1055))

- **parser**: More robust flow meter name parsing
  ([`1b77ee2`](https://github.com/DAM-CTD-Software/ctdam/commit/1b77ee2a5415158295a9b9671f69a6d255f8171c))

- **parser**: Proper in and out parsing of qc flags
  ([`c3c0682`](https://github.com/DAM-CTD-Software/ctdam/commit/c3c06825837a6b16276be0dcbb41d73e37b3962a))

- **parser**: Use flexible default dimension parsing
  ([`766335c`](https://github.com/DAM-CTD-Software/ctdam/commit/766335c77bd99b69913decfa0f4151211798de3c))

- **parser**: Use station info without cruise name in station attribute
  ([`00e19c3`](https://github.com/DAM-CTD-Software/ctdam/commit/00e19c3c001a106cab34b6ce0cb39f0f4bd69f77))

- **proc**: No global ds in workflows
  ([`4f6849d`](https://github.com/DAM-CTD-Software/ctdam/commit/4f6849d5654dc660a49d53c99b9760e04c3ab8c7))

- **proc**: Quality flag handling while binning
  ([`e9d4678`](https://github.com/DAM-CTD-Software/ctdam/commit/e9d4678852d4ea60c769bed4d7b25495e9ac7077))

- **proc**: Stop suffixing binning name with '\_bins'
  ([`de4348b`](https://github.com/DAM-CTD-Software/ctdam/commit/de4348b125374fe47d7a01833603c8d33c5aff93))

- **vis**: Ensure cnv data format in plots
  ([`b615e35`](https://github.com/DAM-CTD-Software/ctdam/commit/b615e35e86ef58aef6f21257aa5894655681c38b))

### Chores

- Final testing on python 3.15
  ([`9728a0b`](https://github.com/DAM-CTD-Software/ctdam/commit/9728a0b44f399e412532d3818d946923e37a0e93))

- Pylatex dependency for report generation
  ([`c8890cd`](https://github.com/DAM-CTD-Software/ctdam/commit/c8890cd5c9128f645585135be4ed6eb1a544ba5c))

- Remove specific gitpython version forcing after upstream fix
  ([`39a6605`](https://github.com/DAM-CTD-Software/ctdam/commit/39a660561d86202bf3263b9f51d1844a519052b9))

### Features

- Tidy sensor parsing for simplified downstream usage
  ([`0f58b6d`](https://github.com/DAM-CTD-Software/ctdam/commit/0f58b6db83dc1a784b4c8b9daa8e19df6a97f252))

- **entry**: Added report section to streamline cruise publishing
  ([`3252f03`](https://github.com/DAM-CTD-Software/ctdam/commit/3252f03357a51e6fded49b4586487f58d3641873))

- **entry**: Export casts to individual files
  ([`d375f74`](https://github.com/DAM-CTD-Software/ctdam/commit/d375f7402ae5523f90a0f88a383bdca9dc28ba3b))

- **parser**: Add netCDF parsing to parse() function
  ([`7480a46`](https://github.com/DAM-CTD-Software/ctdam/commit/7480a461ff75ee11cfaecf5f10fe7061905838b9))

- **parser**: Correct CNV export of binned data
  ([`cd63194`](https://github.com/DAM-CTD-Software/ctdam/commit/cd63194351aae175169143618d4682f5635ab751))

- **qc**: Flag temperature, conductivity and oxygen in bad flow time intervals
  ([`4d10fc4`](https://github.com/DAM-CTD-Software/ctdam/commit/4d10fc41577f0bc1369dc8fd0140bd5494255ef5))

### Refactoring

- Requested changes refactor
  ([`200edc8`](https://github.com/DAM-CTD-Software/ctdam/commit/200edc842340c729993eaa7353f976047fb5f2c1))

### Testing

- **proc**: Fix variable comparison in test_bin_avg
  ([`6e3c8ec`](https://github.com/DAM-CTD-Software/ctdam/commit/6e3c8ec57610d3c75f1c307aa68b92428a56ca1e))

## v2.14.0 (2026-10-07)

### Features

- **parser**: Added parsing for SBE37 data
  ([#228](https://github.com/DAM-CTD-Software/ctdam/pull/228),
  [`c8f3c5e`](https://github.com/DAM-CTD-Software/ctdam/commit/c8f3c5e19fcee5ae09e933d43f000c38ef5cc906))

## v2.13.0 (2026-10-07)

### Features

- Added base uncertainty handling to main seabird sensors
  ([`b127ba3`](https://github.com/DAM-CTD-Software/ctdam/commit/b127ba30fe616c583a73029adf0b7417541a6c37))

## v2.12.0 (2026-10-06)

### Features

- **entry**: Restyled GUI processing workflow editor with Qt
  ([`3d4d56a`](https://github.com/DAM-CTD-Software/ctdam/commit/3d4d56a90ff8337e90f82c709b48949a32201695))

## v2.11.0 (2026-10-02)

### Features

- **qc**: Add flow_meter range limits and test for qc flags
  ([`e1964a1`](https://github.com/DAM-CTD-Software/ctdam/commit/e1964a18d14c908e5ce050f9bc9d13ead4d0f515))

- **qc**: Flag temperature, conductivity and oxygen in bad flow time intervals
  ([`4a637af`](https://github.com/DAM-CTD-Software/ctdam/commit/4a637af0b3be14ddaac98627013f7439cd2af2ca))

### Refactoring

- Requested changes refactor
  ([`ef2fa08`](https://github.com/DAM-CTD-Software/ctdam/commit/ef2fa08da056ca4bbe59ce6f355524cc1e7eb9f3))

### Testing

- **parser**: Test flow quality checks run automatically after HEX and CNV parsing
  ([`d0d83a0`](https://github.com/DAM-CTD-Software/ctdam/commit/d0d83a0b985807da603b90ec4f0fd3633f14bfec))

- **qc**: Add flow meter interval check function test
  ([`26abf07`](https://github.com/DAM-CTD-Software/ctdam/commit/26abf07a552771b9e91fd105ed8da38276714024))

## v2.10.0 (2026-09-24)

### Features

- **parser**: Convert user polynomial sensor data
  ([`7e62b4e`](https://github.com/DAM-CTD-Software/ctdam/commit/7e62b4e13c9fe51f6c557fab1b7f31c66e42d09c))

## v2.9.0 (2026-09-24)

### Bug Fixes

- **export**: Add missing flag column to cnv output
  ([`90767e9`](https://github.com/DAM-CTD-Software/ctdam/commit/90767e939eb5bc4d7e4692da661020141e75c535))

- **export**: Prevent doubled crlf line endings in bottlefiles on windows
  ([`d6d4474`](https://github.com/DAM-CTD-Software/ctdam/commit/d6d44742810987d7a5a87472e0a63ab9c459545f))

- **export**: Use CRLF line endings for Sea-Bird CNV compatibility
  ([`f6259bf`](https://github.com/DAM-CTD-Software/ctdam/commit/f6259bf258264931115432e34438c7a7fe4cbe97))

- **parser**: Keep empty xml elements as they are
  ([`6577891`](https://github.com/DAM-CTD-Software/ctdam/commit/6577891fe0be7884a4b3479fad4d7ee7f23f4188))

- **parser**: Sensor metadata as JSON and rebuild xml on hex to cnv export
  ([`62f5171`](https://github.com/DAM-CTD-Software/ctdam/commit/62f51716113dec3bb65da706a9134eb46e0ce912))

### Features

- **parser**: Added json metadata to cnv xml helper function
  ([`70998d6`](https://github.com/DAM-CTD-Software/ctdam/commit/70998d6e4301bff2c96ef8bd3c56bb8168267ab1))

- **parser**: Added readable sensor metadata for HEX and CNV
  ([`91d4823`](https://github.com/DAM-CTD-Software/ctdam/commit/91d4823cf51228e213fe92d7bf7da4dd73a6f46b))

- **parser**: Directly give out sensor metadata as json
  ([`77754a1`](https://github.com/DAM-CTD-Software/ctdam/commit/77754a1b242d7d8f1bb796dc32776ca80ed7c523))

### Testing

- **parser**: Testing meta-data round trips in prepreration for refactor
  ([`c1367ef`](https://github.com/DAM-CTD-Software/ctdam/commit/c1367ef4f7cee6874ca0907c9ae9c7636d28cd6e))

## v2.8.0 (2026-09-23)

### Features

- **parser**: Add salinity calculation to sbe19 parser
  ([`f3e4581`](https://github.com/DAM-CTD-Software/ctdam/commit/f3e45813136b38272ed28251efd570ffad83c77f))

- **parser**: Added a parser for sbe19 tsv
  ([`e58098e`](https://github.com/DAM-CTD-Software/ctdam/commit/e58098e5a571d0fa225d6ec048b1fb3ea17588c0))

- **parser**: Ruff formating applied
  ([`5c0b1a1`](https://github.com/DAM-CTD-Software/ctdam/commit/5c0b1a195acd1ad3558cca0c93b250facf18945f))

### Refactoring

- **parser**: Move sbe19 parsing code into read_ctd_data
  ([`8ad17a1`](https://github.com/DAM-CTD-Software/ctdam/commit/8ad17a10a91d8230e7e3fa1e5f4331a387c741fe))

### Testing

- **parser**: Simple sbe19 parsing test
  ([`5512d24`](https://github.com/DAM-CTD-Software/ctdam/commit/5512d241d3b68e031d4655ba80c2fa326e24f50f))

## v2.7.0 (2026-09-17)

### Features

- **qc**: Add xarray range and spike QC accessors
  ([#214](https://github.com/DAM-CTD-Software/ctdam/pull/214),
  [`2d474c1`](https://github.com/DAM-CTD-Software/ctdam/commit/2d474c1d986bffee90875d04e128d172fc9ab017))

## v2.6.0 (2026-09-15)

### Features

- **parser**: Convert a preloaded cnv file to xarray using a method
  ([`111c121`](https://github.com/DAM-CTD-Software/ctdam/commit/111c1210ec2d56004cc6abf334193c1defacbc08))

## v2.5.0 (2026-09-14)

### Chores

- Support python 3.15
  ([`d5af0a8`](https://github.com/DAM-CTD-Software/ctdam/commit/d5af0a8d9c701f2caa873116bca1206f93437b81))

- **deps**: Added jupyterlite and removed obsolete click-extra
  ([`d3dc193`](https://github.com/DAM-CTD-Software/ctdam/commit/d3dc1934c1cb3f0584001c84f56a76d43e46dff7))

### Continuous Integration

- Use built-in submodule initialisation of checkout action
  ([`a2e6943`](https://github.com/DAM-CTD-Software/ctdam/commit/a2e69438721132fbdc2a94e9b7a4cee72bd45b12))

- **deps**: Updated ci dependencies
  ([`7d157e9`](https://github.com/DAM-CTD-Software/ctdam/commit/7d157e970ca1740b430d71b42c9518972b660f96))

### Documentation

- Added a jupyter notebook to display functionality
  ([`4f4d4c3`](https://github.com/DAM-CTD-Software/ctdam/commit/4f4d4c3f867ead5c9cb0e29139b6e1f8608901a6))

- Added test files for jupyter session
  ([`93ca4e7`](https://github.com/DAM-CTD-Software/ctdam/commit/93ca4e78746d278891494cd72b882a22defb168f))

- **ci**: Update path to html plot
  ([`7827bf8`](https://github.com/DAM-CTD-Software/ctdam/commit/7827bf844be3b9ac8984df09baf42fdc319134a5))

### Features

- **parser**: Streamline sensor xml data handling
  ([#209](https://github.com/DAM-CTD-Software/ctdam/pull/209),
  [`652b127`](https://github.com/DAM-CTD-Software/ctdam/commit/652b127a2734b9fea9ca9be1c4dd46a957b30362))

## v2.4.1 (2026-09-08)

### Bug Fixes

- Check availability of bokeh prior to usage
  ([`58082e5`](https://github.com/DAM-CTD-Software/ctdam/commit/58082e517042eb40b7ee582692952a5f0669e105))

### Chores

- Remove obsolete available_modules
  ([`ef85b4e`](https://github.com/DAM-CTD-Software/ctdam/commit/ef85b4ee65f3bcce03d78594bc1479857c646734))

### Continuous Integration

- Only install base and test dependencies for testing
  ([`dd1e49a`](https://github.com/DAM-CTD-Software/ctdam/commit/dd1e49ad914532281bc60bf4a6a0197a7526ac71))

### Documentation

- Display designated api functions
  ([`847d866`](https://github.com/DAM-CTD-Software/ctdam/commit/847d866966e654f6fc9192afa5effa10d00c6659))

- Misc fixes
  ([`14ae497`](https://github.com/DAM-CTD-Software/ctdam/commit/14ae4975f4bd4d52039dcd3ae4a11cebca1757ed))

## v2.4.0 (2026-09-01)

### Bug Fixes

- Apply name handling to cast_borders
  ([`97de8a9`](https://github.com/DAM-CTD-Software/ctdam/commit/97de8a9585c9bdca8a00009c4ed1eb0e2d3e59a8))

- Cast border processing module quirks
  ([`4b2c665`](https://github.com/DAM-CTD-Software/ctdam/commit/4b2c665da501efae09eb09e3f5aac11013c4803c))

- Explicit AttributeError instead of implicit None in custom **getattr**
  ([`268ff42`](https://github.com/DAM-CTD-Software/ctdam/commit/268ff42a8fa6e4d374446c24bfad7c4ee31bcaba))

- Failure handling of gsw functions as modules
  ([`f11c30f`](https://github.com/DAM-CTD-Software/ctdam/commit/f11c30ff77ebbeecbab391820938788d3ac9255b))

- Handle non-existing standard name in some variables
  ([`b30b08f`](https://github.com/DAM-CTD-Software/ctdam/commit/b30b08fd22fca064379504dddedb247e8651df7f))

- Hex to xmlcon mapping case insensitive
  ([`8c108f3`](https://github.com/DAM-CTD-Software/ctdam/commit/8c108f33b884e7785371a1946f164c2e00c7be9c))

- Import **future** annotations for python 3.12 and 3.13 compatibility
  ([`24f284e`](https://github.com/DAM-CTD-Software/ctdam/commit/24f284e541c540d8df05fbd759e52630097b866a))

- Processing module standard name handling
  ([`8189478`](https://github.com/DAM-CTD-Software/ctdam/commit/818947866aada51b50902331c02250aa04f0597e))

- Remove obsolete plotting option
  ([`3ddbe6a`](https://github.com/DAM-CTD-Software/ctdam/commit/3ddbe6a31f7dca23b37d0f1dc820433bb2d2d8f8))

- Small plotting inconsistencies
  ([`6d645c7`](https://github.com/DAM-CTD-Software/ctdam/commit/6d645c779ee88300d331d98a500fd52e1e060755))

### Chores

- Removed unsupported python 3.11 classifier
  ([`bcadbc5`](https://github.com/DAM-CTD-Software/ctdam/commit/bcadbc56995a917eb865586e126f1be49537cba9))

### Continuous Integration

- Pin gitpython version to circumvent python-semantic-release problem
  ([`03883b1`](https://github.com/DAM-CTD-Software/ctdam/commit/03883b1506b2f50fb1319835de57a1315d3e614f))

### Documentation

- Update readme to new terminology and features
  ([`aded4da`](https://github.com/DAM-CTD-Software/ctdam/commit/aded4dab0d2a6439479873accfe5e6d2e6b81101))

- Updated docstrings for entry points
  ([`76de355`](https://github.com/DAM-CTD-Software/ctdam/commit/76de355d01059cc82a5b5e75ef6463fbc332f831))

- Xarray description and misc usage updates
  ([`3489db7`](https://github.com/DAM-CTD-Software/ctdam/commit/3489db72baea2136f8088b041c1d805285879431))

### Features

- Accessor for source path
  ([`4cb6965`](https://github.com/DAM-CTD-Software/ctdam/commit/4cb6965cf4efa9e94868003f572704ae748f6220))

- Added a bokeh plotting accessor
  ([`381a93a`](https://github.com/DAM-CTD-Software/ctdam/commit/381a93a88ffdd8ded20d9fc00010c04f5a15515e))

- Direct calling of all processing modules with all their synonymic names
  ([`8e3c1bf`](https://github.com/DAM-CTD-Software/ctdam/commit/8e3c1bffa3b45a6d91d11071b749e2959ccaa637))

- Global cast border call for all parsed datasets
  ([`03da095`](https://github.com/DAM-CTD-Software/ctdam/commit/03da095e75317f6567712042318c721d1d975d76))

- Grand 'ctd' accessor that wraps all other accessors for convenience
  ([`e1d7b42`](https://github.com/DAM-CTD-Software/ctdam/commit/e1d7b421fd981c931eb76c7f1bc923b6bcd4f681))

- Only try to parse known data files
  ([`e6b460f`](https://github.com/DAM-CTD-Software/ctdam/commit/e6b460fd75f098303fadfccac6b6991b36425a86))

- Optional multiprocessing inside Casts
  ([`e47ec1d`](https://github.com/DAM-CTD-Software/ctdam/commit/e47ec1df615cc3734555d560327521b1292eb8b1))

- Overview over all bottles closed during a cruise
  ([`8a4e34f`](https://github.com/DAM-CTD-Software/ctdam/commit/8a4e34fe691cdfce2d4b53dcdd9927054d6905e7))

- Replaced cruise_plots with general plot function
  ([`6af360e`](https://github.com/DAM-CTD-Software/ctdam/commit/6af360e93e6364c03c94001a2ba6677bc464503e))

- Synonyms for every processing module
  ([`4028ab6`](https://github.com/DAM-CTD-Software/ctdam/commit/4028ab692a08d8f987bbb0232500afd6feb8b88f))

### Refactoring

- Collect high level entry functions in one location
  ([`052ed37`](https://github.com/DAM-CTD-Software/ctdam/commit/052ed37644166bce03e42c391afd3475d4bac4a9))

- Mapping processing modules with multiple names
  ([`8d1600b`](https://github.com/DAM-CTD-Software/ctdam/commit/8d1600b9741c2cc2637c4ac767d1d2bfdd526ad3))

- Only expose dedicated entry functionality through **init**'s
  ([`8d49bb2`](https://github.com/DAM-CTD-Software/ctdam/commit/8d49bb274074bbd69ba51fd7671dbceb6a913598))

- Rename read_ctd_data to parse
  ([`949b12e`](https://github.com/DAM-CTD-Software/ctdam/commit/949b12e5d031a6392d654faf523082ad93963508))

- Treat casts as high-level entry point
  ([`1df2db6`](https://github.com/DAM-CTD-Software/ctdam/commit/1df2db658129cc79b3ded5d695288dc586d375c5))

## v2.3.0 (2026-08-25)

### Features

- **parser**: Run cast_borders automatically on hex parsing
  ([`105182c`](https://github.com/DAM-CTD-Software/ctdam/commit/105182c1f55c616bf9d87c53545b69ec589b056a))

## v2.2.0 (2026-08-24)

### Features

- **proc**: Replaced seabirdscientific in processing funktion
  ([`9b9a3e9`](https://github.com/DAM-CTD-Software/ctdam/commit/9b9a3e95706e13620908d0ee2fcbe867a6dcb7b2))

## v2.1.0 (2026-08-20)

### Features

- **proc**: Cast borders processing module
  ([`665d05c`](https://github.com/DAM-CTD-Software/ctdam/commit/665d05cb389163b85cc602940c4d44e36ae71a02))

## v2.0.1 (2026-08-19)

### Bug Fixes

- Fail safe size calculation, not relying on 'scan' dim
  ([`074ad61`](https://github.com/DAM-CTD-Software/ctdam/commit/074ad61f20791a58309d1160ae333c37faea64f2))

- Metadata provenance line during conversion and processing
  ([`d755627`](https://github.com/DAM-CTD-Software/ctdam/commit/d755627126d910163220256c1b53e07626727092))

- Return processed arrays in accessor
  ([`11e2fcb`](https://github.com/DAM-CTD-Software/ctdam/commit/11e2fcb88702a24c5090d706565198f9a696792f))

- Set 'scan' as explicit array coordinate
  ([`2fd774e`](https://github.com/DAM-CTD-Software/ctdam/commit/2fd774e6ff29eb48385d6365bc30dab361219c26))

### Chores

- Remove python 3.11 as supported version
  ([`f419b82`](https://github.com/DAM-CTD-Software/ctdam/commit/f419b826352d4a851cfdbe7ac0acd512a7c211e9))

### Continuous Integration

- Add python 3.11-3.14 pull-request test matrix
  ([`0f7b3b2`](https://github.com/DAM-CTD-Software/ctdam/commit/0f7b3b2f923b84a19e147610d2e0582256efdb9c))

## v2.0.0 (2026-08-18)

### Bug Fixes

- Circumvent hex-xmlcon mapping errors inside odf.sbe
  ([`0c21c5d`](https://github.com/DAM-CTD-Software/ctdam/commit/0c21c5d3b65423e6b33d4e25ee1272c9b2332a6a))

- Correct padding in wfilter to avoid edge effects
  ([`921acce`](https://github.com/DAM-CTD-Software/ctdam/commit/921acceb147ccb8da5e4a65fe98468e4452a4280))

- Correctly sort xarray ctd data
  ([`6761b53`](https://github.com/DAM-CTD-Software/ctdam/commit/6761b53824dde34836717deb7f6b24be3079d07a))

- Do not hide all exceptions inside processing workflows
  ([`4bc7596`](https://github.com/DAM-CTD-Software/ctdam/commit/4bc7596589eba2969d3edafac6103d66d2e7d41e))

- Generic binning using xarray-built-in-functionality
  ([`ed8e1af`](https://github.com/DAM-CTD-Software/ctdam/commit/ed8e1afcceadf50c030c25714aef354c851c615d))

- Misc small edits which surfaced with conversion and processing test
  ([`5e701e8`](https://github.com/DAM-CTD-Software/ctdam/commit/5e701e8168e662ffa1025da7a2ab48e8ab905f3a))

- Pre-check teos variable existence before calculation
  ([`efafcde`](https://github.com/DAM-CTD-Software/ctdam/commit/efafcde500689052f2a8e3efdd3987122ec3f30f))

- Processing of a single file in entry function
  ([`5de712c`](https://github.com/DAM-CTD-Software/ctdam/commit/5de712c87fd71ca6487dfa317b31cfc6f8ada66f))

- Remove obsolete accessor import that leads to circular import
  ([`a64798a`](https://github.com/DAM-CTD-Software/ctdam/commit/a64798a470c13a713ac7cd58e3e7535764b31337))

- Set time as normal data variable in bottle overview
  ([`f83d0c7`](https://github.com/DAM-CTD-Software/ctdam/commit/f83d0c7ea2dfe4be1abf3900721368dee23d2a30))

- Small fixes
  ([`6657ae0`](https://github.com/DAM-CTD-Software/ctdam/commit/6657ae0459a7913f1df0af903bb86b4d67dc3b30))

- Streamline output path handling of bottle files
  ([`5f15413`](https://github.com/DAM-CTD-Software/ctdam/commit/5f15413e213d12afb472cb5dbec2da1b85c63143))

- Use MissingParameterError consistently across processing
  ([`5046c0d`](https://github.com/DAM-CTD-Software/ctdam/commit/5046c0da712f6194fd17b0d89c78681f3a54f6ad))

- Wrong flag array inside wildedit logic
  ([`2bec032`](https://github.com/DAM-CTD-Software/ctdam/commit/2bec03277af7239158aa71c6d12f864b6c5e606e))

- **parser**: Allow empty provenance information when looking for last
  ([`2297983`](https://github.com/DAM-CTD-Software/ctdam/commit/2297983f5f2b13189c5165beeb6aab0c821dd628))

### Chores

- Added new conversion dependencies
  ([`e10eae2`](https://github.com/DAM-CTD-Software/ctdam/commit/e10eae2c92b8d2f69f4f1c35327f548e51860895))

- All low caps inside mapping file
  ([`8234d94`](https://github.com/DAM-CTD-Software/ctdam/commit/8234d94a4418f811b0dcdd46f770fdbf001b9b74))

- Remove pytest marker to run seabird binaries
  ([`090e0bd`](https://github.com/DAM-CTD-Software/ctdam/commit/090e0bd16e918939a6d000c6d6f6f89be04aa199))

- Removed conversion test file
  ([`e633d14`](https://github.com/DAM-CTD-Software/ctdam/commit/e633d14b8065c706bc18f5edb53cd0657049b122))

- Udpate coverage options
  ([`473e697`](https://github.com/DAM-CTD-Software/ctdam/commit/473e6978f0f98d4bda8e1c413b3c7aebc7ad5508))

### Code Style

- Applied ruff formatting
  ([`d3f49bc`](https://github.com/DAM-CTD-Software/ctdam/commit/d3f49bc431fb09f5cc7cd1251afe8f30803ab8ee))

- Removed unnecessary gsw_xarray imports
  ([`987ba99`](https://github.com/DAM-CTD-Software/ctdam/commit/987ba992ab8984c46bf43726b14362b1c79129c5))

### Continuous Integration

- Test settings to skip legacy tests
  ([`83f2f65`](https://github.com/DAM-CTD-Software/ctdam/commit/83f2f6512bdcbf4ee7ef6107df957796181d1269))

### Documentation

- Updated to xarray structure
  ([`b5b4872`](https://github.com/DAM-CTD-Software/ctdam/commit/b5b4872373a91cab38719f73c057c339f4cae2ba))

- **parser**: Initial docstrings
  ([`e1829cd`](https://github.com/DAM-CTD-Software/ctdam/commit/e1829cdc3fc0f992fc34fd433e22b70a3e89452e))

### Features

- Accessor to generate the base teos10 variables
  ([`d66dc37`](https://github.com/DAM-CTD-Software/ctdam/commit/d66dc3795b8f3f0b520f5612a1f39c669612bc6c))

- All conversion functions added
  ([`7b5ac83`](https://github.com/DAM-CTD-Software/ctdam/commit/7b5ac835790b3520531d800abfd627f028ba6c93))

- Allow empty processing module info to allow printing of metadata line
  ([`d33acf7`](https://github.com/DAM-CTD-Software/ctdam/commit/d33acf7bf0b4b9e650659b14c35cbb6553d5cfad))

- Allow path to dir in bottle log file parsing
  ([`c0a424b`](https://github.com/DAM-CTD-Software/ctdam/commit/c0a424b3b8fbac5047f11acec9551cd14bcf826d))

- Bin-state parsing
  ([`9aedf01`](https://github.com/DAM-CTD-Software/ctdam/commit/9aedf016cff25985e9c545e7d848cd8cf82d86bb))

- Export bottle file from xarray structure
  ([`fb0c093`](https://github.com/DAM-CTD-Software/ctdam/commit/fb0c093f9191a004e2f8cf554e108567c6fe54db))

- First xarray implementation for cnv files
  ([`29bcffc`](https://github.com/DAM-CTD-Software/ctdam/commit/29bcffc32bd885d314ebe620c71c810554bb9333))

- Hex to xarray conversion
  ([`2c6589d`](https://github.com/DAM-CTD-Software/ctdam/commit/2c6589db1de78bb0f7dc794358163a87e062d05b))

- High-level processing entry function
  ([`8141c51`](https://github.com/DAM-CTD-Software/ctdam/commit/8141c51252061b95630b6a974dfedaf1ca6b74f7))

- Input parsing of bl info to ctd xarray and bottle averaging
  ([`0579966`](https://github.com/DAM-CTD-Software/ctdam/commit/05799666ffca8686d2d41ac08fdcd7ab4eb53e11))

- Parse oxygen from cnv into xarray
  ([`f58ebd1`](https://github.com/DAM-CTD-Software/ctdam/commit/f58ebd10e4dd33b19f30bcecae0a283cfe81cdbd))

- Parse sample_rate to output cnv
  ([`c842483`](https://github.com/DAM-CTD-Software/ctdam/commit/c8424836510715b36af1c1f530c7dfc74225ca5a))

- Refactored metadata structure and added cnv export
  ([`25a0002`](https://github.com/DAM-CTD-Software/ctdam/commit/25a0002f6a17ccd3b67a1485bcf01c64f5409dfe))

- Restructured HexFile and XMLCONFile with new conversion methods
  ([`fa3d27f`](https://github.com/DAM-CTD-Software/ctdam/commit/fa3d27faa07aeb795ebcb0aa66c6f720d89b92cc))

- Sample rate parsing from data
  ([`9bfb5e9`](https://github.com/DAM-CTD-Software/ctdam/commit/9bfb5e961e55363ea8c967866e1b16dea468710d))

- Unit conversion code
  ([`810886b`](https://github.com/DAM-CTD-Software/ctdam/commit/810886b5d4d5b79d1bba5a52d5f647beead49b04))

- Use sst2xarray parser in read_ctd_data
  ([`268ba98`](https://github.com/DAM-CTD-Software/ctdam/commit/268ba98065e18f3e074dfc202a07d1e7437989f0))

- **conv**: Hex parsing to common xarray structure
  ([`340016c`](https://github.com/DAM-CTD-Software/ctdam/commit/340016ca3bf16c08962513bc2356f95d24fd8449))

- **conv**: New version of hex to xarray based on ctdproc and odfsbe
  ([`d2d15fb`](https://github.com/DAM-CTD-Software/ctdam/commit/d2d15fb18ea45ba39bebe2fc1d8c74a8552535e2))

- **parser**: Adding provenance metadata after hex conversion
  ([`1e3569e`](https://github.com/DAM-CTD-Software/ctdam/commit/1e3569e5d713fda7962d3c41151dd3cd16872eeb))

- **parser**: Convert SST CTD data to xarray
  ([`7930801`](https://github.com/DAM-CTD-Software/ctdam/commit/79308017dde9eb9f079101bdd26089b5fe20f868))

- **parser**: Re-implement data gap handling in xarrays
  ([`df4c9ba`](https://github.com/DAM-CTD-Software/ctdam/commit/df4c9baad6d7dc3aef905ab77a13ba50a586a4e6))

- **proc**: Added bottle file creation processing module
  ([`cc1ff2b`](https://github.com/DAM-CTD-Software/ctdam/commit/cc1ff2b1f4c12078b72c314c4f22f1735e1f0e9d))

- **utils**: Convert lat and lon to float
  ([`b88cc4e`](https://github.com/DAM-CTD-Software/ctdam/commit/b88cc4ef436dbfe2b9eb0ebdb353af376224baab))

### Refactoring

- BottleLogFile parsing and removed legacy parsing files
  ([`7758594`](https://github.com/DAM-CTD-Software/ctdam/commit/77585945e12c01abcc051e6897d6e1bb392bb022))

- Follow these accessor changes in module
  ([`0b11518`](https://github.com/DAM-CTD-Software/ctdam/commit/0b1151841653f9f805872a199fd800ef16c48513))

- Migrated procedure code streamlined into workflows
  ([`29aae4f`](https://github.com/DAM-CTD-Software/ctdam/commit/29aae4f2bbc2156426a25348e74148e72f1bda46))

- Moved coords and attrs creation out of cnv parsing
  ([`1389436`](https://github.com/DAM-CTD-Software/ctdam/commit/1389436f71dfc1bb8218f80d11e0d44aa6963258))

- Package import handling
  ([`cef8b7f`](https://github.com/DAM-CTD-Software/ctdam/commit/cef8b7fed36da4af2654f99149bebc64e67fed04))

- Re-add module shortcuts
  ([`361ae54`](https://github.com/DAM-CTD-Software/ctdam/commit/361ae54bad5f46b69a3638a82f8ef59b934c6e93))

- Remove legacy code
  ([`ea03c58`](https://github.com/DAM-CTD-Software/ctdam/commit/ea03c58ad166d4ecefc8dd652da782d0dd5ae31b))

- Set @property to accessor methods for easier data retrieval
  ([`d0d51a6`](https://github.com/DAM-CTD-Software/ctdam/commit/d0d51a62a5b384eba04cf4a8e0b3a9f5b364618b))

- Some restructuring of the accessor methods
  ([`011672d`](https://github.com/DAM-CTD-Software/ctdam/commit/011672d757626f6f6d48d9d1ec28a60c2942ce14))

- Tidy accessor code
  ([`396309a`](https://github.com/DAM-CTD-Software/ctdam/commit/396309aa19e784b8f6bf7eebb25b7b289a1f60d8))

- Using xarrays inside casts and visualize
  ([`7694da7`](https://github.com/DAM-CTD-Software/ctdam/commit/7694da786e6e22abfba0f4bb8be5d81d88f9db60))

- **entry**: Migrated CLI to use xarray
  ([`7e2a3b4`](https://github.com/DAM-CTD-Software/ctdam/commit/7e2a3b4805d6487ad911155eeba4a3883663100e))

- **parser**: BottleFile using new SeabirdDataFile parent class
  ([`586337a`](https://github.com/DAM-CTD-Software/ctdam/commit/586337a91f2ffd15582e15a41a9185a76ec56efb))

- **parser**: Made xarray structure parsing more readable/debuggable
  ([`016d2b2`](https://github.com/DAM-CTD-Software/ctdam/commit/016d2b20a878a1a613452e8c1a885896d7cfb344))

- **parser**: Use parameter addition accessor inside cnv parser
  ([`13c9ccb`](https://github.com/DAM-CTD-Software/ctdam/commit/13c9ccbab3d9644af269deebf07b96a805b9f041))

- **proc**: Remove obsolete seabird processing binary calling code
  ([`eb79189`](https://github.com/DAM-CTD-Software/ctdam/commit/eb791895db8cbe46b825054053052d6817146c5c))

### Testing

- Fixed wildedit call
  ([`5ba1fff`](https://github.com/DAM-CTD-Software/ctdam/commit/5ba1fff123a1c7114938d970f7dba63c163e1a61))

- Legacy test clean up
  ([`6324d74`](https://github.com/DAM-CTD-Software/ctdam/commit/6324d7436bf6e1e2f2774510710ce01f5e078b95))

- Refactored a few test inconsistencies
  ([`e5f40fe`](https://github.com/DAM-CTD-Software/ctdam/commit/e5f40fe01ac57dc643b90dd05f191e28031392cf))

- Refactored tests
  ([`82fcd12`](https://github.com/DAM-CTD-Software/ctdam/commit/82fcd12e7283e72a4f1ffdcc5f791f60475f9ea6))

- Test file for unclassified tests
  ([`692d4f0`](https://github.com/DAM-CTD-Software/ctdam/commit/692d4f0942273e8fab0d539b96a64341b58db1a4))

- Wrong target hex number
  ([`6e12a0d`](https://github.com/DAM-CTD-Software/ctdam/commit/6e12a0de7cb6aaf6669ed3dbb2dfe08bcd22fd8b))

- **ci**: Parallelize pull request tests
  ([`4a2cd4a`](https://github.com/DAM-CTD-Software/ctdam/commit/4a2cd4aeaf524bf516e9bc68bf51f68fa2bc3ba6))

- **parser**: Use real test to check on btl file creation
  ([`2a1adb2`](https://github.com/DAM-CTD-Software/ctdam/commit/2a1adb2f7fab6a21425be4c115ebe7e9fdbdbdb7))

### Breaking Changes

- **parser**: Last commit of v2-refactor

## v1.13.2 (2026-07-23)

### Bug Fixes

- **conv**: Scantime attribute in xmlcon was not properly used during conversion
  ([`9e9dc92`](https://github.com/DAM-CTD-Software/ctdam/commit/9e9dc92d75e7bc380cc3dcb35eb7505fdc4e8a16))

## v1.13.1 (2026-07-07)

### Bug Fixes

- **parser**: Stop showing every single plot in casts
  ([`6de6007`](https://github.com/DAM-CTD-Software/ctdam/commit/6de6007d1737eeda346c5b96e8f9682f474e8e4e))

- **vis**: Favicon path not always available
  ([`b9caa43`](https://github.com/DAM-CTD-Software/ctdam/commit/b9caa438a6c33e069e57357ae6806580bb96ec2f))

## v1.13.0 (2026-07-03)

### Features

- **qc**: Added CTD quality flags and basic range and spike checks
  ([#100](https://github.com/DAM-CTD-Software/ctdam/pull/100),
  [`d160533`](https://github.com/DAM-CTD-Software/ctdam/commit/d1605334566c37c4d7147f3852c828ea8c1b4b2e))

## v1.12.0 (2026-07-03)

### Features

- **proc**: Export original Sea-Bird .btl file to disk
  ([#104](https://github.com/DAM-CTD-Software/ctdam/pull/104),
  [`deb7e7f`](https://github.com/DAM-CTD-Software/ctdam/commit/deb7e7f38706bda6ed7a5e075a30cda929f013f4))

## v1.11.0 (2026-06-29)

### Bug Fixes

- **conv**: Fix typos that were migration artifacts
  ([`6005db9`](https://github.com/DAM-CTD-Software/ctdam/commit/6005db9e5b8954316b6839bdfe9d6af5ce9446a7))

### Features

- **conv**: Added function for combining downcast start and soaking detection
  ([#97](https://github.com/DAM-CTD-Software/ctdam/pull/97),
  [`b6d005e`](https://github.com/DAM-CTD-Software/ctdam/commit/b6d005e7f2e995e00ce644aa0afa96077f599a54))

- **parser**: Added a metadata class for CTD data
  ([`e117181`](https://github.com/DAM-CTD-Software/ctdam/commit/e11718158de3b4ba9f289c179994ebf9f680aab8))

- **parser**: Allow a simple list for processing module selection
  ([`bdc5d87`](https://github.com/DAM-CTD-Software/ctdam/commit/bdc5d87ac5a8da74f26181093c947bacc8dfc6cf))

- **parser**: Parser for Sea&Sun (SST) CTD data
  ([`9cfafbb`](https://github.com/DAM-CTD-Software/ctdam/commit/9cfafbb9a77d7b956a20a80c620e43b80488fd39))

### Refactoring

- **parser**: Throw more precise custom Exception on reading empty files
  ([`0082bd6`](https://github.com/DAM-CTD-Software/ctdam/commit/0082bd6eb736988b12dbc291774f8f3984d6333a))

### Testing

- **parser**: Handle non-existing files in tests
  ([`e611421`](https://github.com/DAM-CTD-Software/ctdam/commit/e611421d76fa2c860927be1d95c92c86fd8df18e))

## v1.10.0 (2026-06-23)

### Features

- **conv**: Prints custom parameters from cast_borders
  ([#92](https://github.com/DAM-CTD-Software/ctdam/pull/92),
  [`900748e`](https://github.com/DAM-CTD-Software/ctdam/commit/900748e3c070f0cd8e56f59e93960f30b5799618))

### Testing

- **proc**: Updating the number of gsw functions after gsw update
  ([`296668d`](https://github.com/DAM-CTD-Software/ctdam/commit/296668d66f04c6d27c996219d286718686d00c3e))

## v1.9.0 (2026-06-22)

### Features

- **conv**: Added a soaking detection algorithm to cast_borders
  ([#91](https://github.com/DAM-CTD-Software/ctdam/pull/91),
  [`be7c20f`](https://github.com/DAM-CTD-Software/ctdam/commit/be7c20f9f165ac3b7bc0d280d280b6e5cd0ee8f7))

## v1.8.0 (2026-06-05)

### Features

- **proc**: Add interpolation option to binning
  ([#86](https://github.com/DAM-CTD-Software/ctdam/pull/86),
  [`85b9ca5`](https://github.com/DAM-CTD-Software/ctdam/commit/85b9ca597b53eeebd6e581ba56f59fa9018f07bb))

## v1.7.0 (2026-06-05)

### Features

- **proc**: Add new loop removal
  ([`5ab90a2`](https://github.com/DAM-CTD-Software/ctdam/commit/5ab90a2956ba6fa332933fe336aaab5166986be4))

- **proc**: Implemented requested changes
  ([`5d1f219`](https://github.com/DAM-CTD-Software/ctdam/commit/5d1f2196c5f27bb4beb89be2e5edbdd0e28536dd))

## v1.6.4 (2026-06-02)

### Bug Fixes

- **conv**: Also parse unix time information to floats when converting from hex
  ([`34ddec4`](https://github.com/DAM-CTD-Software/ctdam/commit/34ddec412bf28ac7642c656d9b14ad8169f80b7a))

### Testing

- **proc**: Skipping empty or one-line data files
  ([`6198132`](https://github.com/DAM-CTD-Software/ctdam/commit/619813252f225dcd40869573ea18ef9c43fb8584))

## v1.6.3 (2026-06-02)

### Bug Fixes

- **parser**: Convert timeU to float not to int
  ([`4d2ca2e`](https://github.com/DAM-CTD-Software/ctdam/commit/4d2ca2e5136af5db525e8956b3fdf7134e486be2))

### Refactoring

- **vis**: Update visualize.py ([#74](https://github.com/DAM-CTD-Software/ctdam/pull/74),
  [`6aced3e`](https://github.com/DAM-CTD-Software/ctdam/commit/6aced3edc88de2bee4553386b5bf170c9ed0bbe0))

- **vis**: Update visualize.py
  ([`62a7f86`](https://github.com/DAM-CTD-Software/ctdam/commit/62a7f865cc49077c7538cdbd1ddbb3fc97a673b6))

## v1.6.2 (2026-06-01)

### Bug Fixes

- **parser**: Replaced every occurence of '\r\n' with os.linesep which is OS-agnostic
  ([#72](https://github.com/DAM-CTD-Software/ctdam/pull/72),
  [`19ece52`](https://github.com/DAM-CTD-Software/ctdam/commit/19ece5201c62b25fdc84c51b26533634bca0ca34))

## v1.6.1 (2026-05-23)

### Bug Fixes

- **parser**: Wrong key name in binavg description output
  ([`7376b07`](https://github.com/DAM-CTD-Software/ctdam/commit/7376b073fd803ad03723344c6a7f42231c314af0))

- **proc**: Only remove loops of unbinned data
  ([`b3e01e1`](https://github.com/DAM-CTD-Software/ctdam/commit/b3e01e1c81d84c815313d2ea624a8d701a46f207))

### Testing

- Adjust tests to cnv binned with seabirds 'binavg'
  ([`a6399ae`](https://github.com/DAM-CTD-Software/ctdam/commit/a6399ae4884ffb7ece07cb0df3865405956425c5))

## v1.6.0 (2026-05-22)

### Chores

- Removal of additional newlines in pyproject.toml
  ([`a13852f`](https://github.com/DAM-CTD-Software/ctdam/commit/a13852fd475fa95a74c6b5f7c5d3fe153047a060))

### Documentation

- **parser**: Adjust docstring to reflect recent changes
  ([`c1027fa`](https://github.com/DAM-CTD-Software/ctdam/commit/c1027fa5253ec161b4e2dbae300628b42df0c543))

### Features

- **parser**: Method to cleanly remove parameters
  ([`76774d0`](https://github.com/DAM-CTD-Software/ctdam/commit/76774d021c51494c525b2fa30bbd16f55de73b95))

- **parser**: Output parsing option to create seabird-readable '.cnv'
  ([`1632ce0`](https://github.com/DAM-CTD-Software/ctdam/commit/1632ce0e7a364e9c224fff4c94b4ac1a8cd6052e))

## v1.5.3 (2026-05-20)

### Bug Fixes

- **parser**: Calculate unixtime in CnvFile
  ([`afec245`](https://github.com/DAM-CTD-Software/ctdam/commit/afec24566c45951634c13b4943255fef6453f49b))

### Refactoring

- **conv**: Unixtime timeU entry in sensor_mapping.toml
  ([`0e1ae1a`](https://github.com/DAM-CTD-Software/ctdam/commit/0e1ae1aa29a6f301343678d4182b537189e4c3ba))

## v1.5.2 (2026-05-20)

### Bug Fixes

- **conv**: More fail-save cast border end point
  ([`4f30541`](https://github.com/DAM-CTD-Software/ctdam/commit/4f305413874615b6569bbff4fda06da1022a4cc9))

### Testing

- **conv**: Updated path to comparison files converted with Sea-Birds 'datcnv'
  ([`fd4ce0d`](https://github.com/DAM-CTD-Software/ctdam/commit/fd4ce0d3cbec7af64860976c53bff3ceaf62ea5c))

## v1.5.1 (2026-05-13)

### Bug Fixes

- Raise custom NoDataError if no data can be detected in Casts initialization
  ([`20a2f84`](https://github.com/DAM-CTD-Software/ctdam/commit/20a2f8428e15ec63e80a0b0f738f638e94abaf33))

- Typo in warning
  ([`3e22276`](https://github.com/DAM-CTD-Software/ctdam/commit/3e222765a84cd536110450925cc9d5dae040bb53))

### Chores

- **deps**: Use last seabirdscientific version that does not use fixed dependencies
  ([`f2b2f29`](https://github.com/DAM-CTD-Software/ctdam/commit/f2b2f293b8e5858623ebefb1377c5c37e816048a))

### Documentation

- Added attribute information to Casts docstring
  ([`ca77897`](https://github.com/DAM-CTD-Software/ctdam/commit/ca77897f2e3c2d8753789ff882013e35079b7ef0))

### Refactoring

- Collected all exceptions in one central file
  ([`f1be827`](https://github.com/DAM-CTD-Software/ctdam/commit/f1be8270cc23a2cddaf01de3b87a6c2d467bf130))

## v1.5.0 (2026-05-07)

### Bug Fixes

- **parser**: Tidy Procedure import
  ([`a4eac9c`](https://github.com/DAM-CTD-Software/ctdam/commit/a4eac9c305854bfae985f0c637f4cb4de79910cf))

### Documentation

- New CTDData and contributing pages in documentation
  ([`54090be`](https://github.com/DAM-CTD-Software/ctdam/commit/54090bec39b2a1e1b752dc8ce10a4f18f97f5c79))

- Updated README with new high-level CTDData methods
  ([`66345fa`](https://github.com/DAM-CTD-Software/ctdam/commit/66345fa8a3d89153d5a1d9597f8583ab663e686b))

- **parser**: Added attributes to DataFile docstring
  ([`9036c5c`](https://github.com/DAM-CTD-Software/ctdam/commit/9036c5c34de909002587f7f7fa141987edf61980))

- **parser**: Depth calculation docstring
  ([`71a08fd`](https://github.com/DAM-CTD-Software/ctdam/commit/71a08fda3c28eed65325874733bad0bb50611834))

- **parser**: Docstrings for CTDData and processing method
  ([`e668d4f`](https://github.com/DAM-CTD-Software/ctdam/commit/e668d4fc0beb0ca8ad122e8be32f517b48de10e3))

### Features

- **parser**: Direct access to plotting functionalities in CTDData
  ([`d5ac55a`](https://github.com/DAM-CTD-Software/ctdam/commit/d5ac55aee21e9e53b3a11c4b6537e9767007e206))

### Refactoring

- **parser**: Removed unused import
  ([`a168bbb`](https://github.com/DAM-CTD-Software/ctdam/commit/a168bbb37bca6f3e34070f6774dffbeefce31b82))

### Testing

- **conv**: Tests for high-level CTDData user methods
  ([`5330c16`](https://github.com/DAM-CTD-Software/ctdam/commit/5330c16554a58213a418910f826f04bd7cf2d94f))

## v1.4.1 (2026-04-29)

### Bug Fixes

- **parser**: Also detect binned data when bin unit is 'db'
  ([`ebd107b`](https://github.com/DAM-CTD-Software/ctdam/commit/ebd107b57d8a6b5d583d0b335b59d8809b490752))

- **parser**: Do not return file info when writing cnv
  ([`370a138`](https://github.com/DAM-CTD-Software/ctdam/commit/370a138c99e58f7e88d96d90190e444255982863))

- **parser**: Give feedback when anomalous casts were detected
  ([`6f4ecc4`](https://github.com/DAM-CTD-Software/ctdam/commit/6f4ecc400853d1142fe502f505dabeaa42e58083))

- **parser**: Skip processing when only hex2py info given in Casts
  ([`d04cbfb`](https://github.com/DAM-CTD-Software/ctdam/commit/d04cbfbd332d0445e8ba1332fa19b51dbf2213c5))

## v1.4.0 (2026-04-27)

### Bug Fixes

- **parser**: Default position is 0 instead of None
  ([`5c06c11`](https://github.com/DAM-CTD-Software/ctdam/commit/5c06c1194371b28fe755cae54e01d8d173b05553))

- **proc**: General unit retrieval for new sample rate after binning
  ([`66dcbbd`](https://github.com/DAM-CTD-Software/ctdam/commit/66dcbbde9be8072ddef64a7127d7da6b3b44863a))

### Features

- Added a process function to CTDData
  ([`7d27a4b`](https://github.com/DAM-CTD-Software/ctdam/commit/7d27a4b14c7fa0f34f2ddcdb79cb38e0960cc12e))

- **conv**: Auto-calculate depth on conversion
  ([`5e1788f`](https://github.com/DAM-CTD-Software/ctdam/commit/5e1788f1fb51232d33909520ec5ef293a214b81e))

- **parser**: Added depth calculation
  ([`2fde3f4`](https://github.com/DAM-CTD-Software/ctdam/commit/2fde3f4cff9607a1509c7f92fad8072e29d3086a))

- **proc**: Auto-calculate depth after binning
  ([`dd212ec`](https://github.com/DAM-CTD-Software/ctdam/commit/dd212ec1cb43fd4907eed5de73980cda9ceb2d0d))

## v1.3.2 (2026-04-23)

### Bug Fixes

- **conv**: Handle oxygen calculation without position information
  ([#30](https://github.com/DAM-CTD-Software/ctdam/pull/30),
  [`0869292`](https://github.com/DAM-CTD-Software/ctdam/commit/08692921561be0c3557fce0177ff9f2df0566e30))

- **proc**: Default auto-running in procedure is False
  ([`c7b7b74`](https://github.com/DAM-CTD-Software/ctdam/commit/c7b7b741e69316f3b7ef13c5615bb9bf08412edf))

### Features

- **conv**: Calculate oxygen also in umol per l
  ([#30](https://github.com/DAM-CTD-Software/ctdam/pull/30),
  [`0869292`](https://github.com/DAM-CTD-Software/ctdam/commit/08692921561be0c3557fce0177ff9f2df0566e30))

## v1.3.1 (2026-04-21)

### Bug Fixes

- **parser**: Sort data after calling processing manually
  ([#25](https://github.com/DAM-CTD-Software/ctdam/pull/25),
  [`fa32e0c`](https://github.com/DAM-CTD-Software/ctdam/commit/fa32e0c2cbf0f78e5bb2d072615a9dad2a92ca71))

- **proc**: Refactored binning to work with fixed bins that do not rely on rounding
  ([#28](https://github.com/DAM-CTD-Software/ctdam/pull/28),
  [`169b5e7`](https://github.com/DAM-CTD-Software/ctdam/commit/169b5e70f22c74e7276ff86d4fc4a19b966754ab))

- **proc**: Round to full digit when bin size 1 or greater
  ([#25](https://github.com/DAM-CTD-Software/ctdam/pull/25),
  [`fa32e0c`](https://github.com/DAM-CTD-Software/ctdam/commit/fa32e0c2cbf0f78e5bb2d072615a9dad2a92ca71))

- **vis**: Catch empty filter leading to '\*\*' which seems to be problematic on windows
  ([#25](https://github.com/DAM-CTD-Software/ctdam/pull/25),
  [`fa32e0c`](https://github.com/DAM-CTD-Software/ctdam/commit/fa32e0c2cbf0f78e5bb2d072615a9dad2a92ca71))

### Continuous Integration

- Try to fix semantic releasing by using the complete git history
  ([#26](https://github.com/DAM-CTD-Software/ctdam/pull/26),
  [`530e7f8`](https://github.com/DAM-CTD-Software/ctdam/commit/530e7f8b683570aa878678e57c245b985f3375d6))

### Documentation

- Fixed wrong version number and url of ctd-processing
  ([#24](https://github.com/DAM-CTD-Software/ctdam/pull/24),
  [`7b8626f`](https://github.com/DAM-CTD-Software/ctdam/commit/7b8626f5842bcc9d11278d1f156d37d14fc92944))

- **deps**: Own dependency group for release dependencies
  ([#24](https://github.com/DAM-CTD-Software/ctdam/pull/24),
  [`7b8626f`](https://github.com/DAM-CTD-Software/ctdam/commit/7b8626f5842bcc9d11278d1f156d37d14fc92944))

### Features

- Auto-load sensor mapping ([#27](https://github.com/DAM-CTD-Software/ctdam/pull/27),
  [`87f0d57`](https://github.com/DAM-CTD-Software/ctdam/commit/87f0d578810ede07abdd6ec49367eb29b6f4e751))

- General sensor mapping retrieval function
  ([#27](https://github.com/DAM-CTD-Software/ctdam/pull/27),
  [`87f0d57`](https://github.com/DAM-CTD-Software/ctdam/commit/87f0d578810ede07abdd6ec49367eb29b6f4e751))

- Sensor metadata for time and coordinates
  ([#27](https://github.com/DAM-CTD-Software/ctdam/pull/27),
  [`87f0d57`](https://github.com/DAM-CTD-Software/ctdam/commit/87f0d578810ede07abdd6ec49367eb29b6f4e751))

- **parser**: Ensure default time and position columns in .cnv if NMEA info available
  ([#27](https://github.com/DAM-CTD-Software/ctdam/pull/27),
  [`87f0d57`](https://github.com/DAM-CTD-Software/ctdam/commit/87f0d578810ede07abdd6ec49367eb29b6f4e751))

- **parser**: Parse the cast starting position
  ([#27](https://github.com/DAM-CTD-Software/ctdam/pull/27),
  [`87f0d57`](https://github.com/DAM-CTD-Software/ctdam/commit/87f0d578810ede07abdd6ec49367eb29b6f4e751))

- **parser**: Use sensor mapping info as default metadata
  ([#27](https://github.com/DAM-CTD-Software/ctdam/pull/27),
  [`87f0d57`](https://github.com/DAM-CTD-Software/ctdam/commit/87f0d578810ede07abdd6ec49367eb29b6f4e751))

### Refactoring

- **conv**: Use general sensor metadata mapping function
  ([#27](https://github.com/DAM-CTD-Software/ctdam/pull/27),
  [`87f0d57`](https://github.com/DAM-CTD-Software/ctdam/commit/87f0d578810ede07abdd6ec49367eb29b6f4e751))

- **parser**: Streamlined netCDF default parameter parsing
  ([#27](https://github.com/DAM-CTD-Software/ctdam/pull/27),
  [`87f0d57`](https://github.com/DAM-CTD-Software/ctdam/commit/87f0d578810ede07abdd6ec49367eb29b6f4e751))

### Testing

- **deps**: Assuring test execution order with pytest-order
  ([#25](https://github.com/DAM-CTD-Software/ctdam/pull/25),
  [`fa32e0c`](https://github.com/DAM-CTD-Software/ctdam/commit/fa32e0c2cbf0f78e5bb2d072615a9dad2a92ca71))

## v1.3.0 (2026-04-08)

### Bug Fixes

- **entry**: Correctly initialize ctdam config file
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **entry**: Fixed file path to via_config.toml
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **parser**: Correct suffix check to distinguish file type
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

### Chores

- Fix readme specification ([#22](https://github.com/DAM-CTD-Software/ctdam/pull/22),
  [`9b91dcb`](https://github.com/DAM-CTD-Software/ctdam/commit/9b91dcb2dd0a1b70f438afeda61930935ce98e9c))

- Ignore untracked git files inside sbs_data
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **deps**: Added myst-parser and click-extra for markdown readme parsing in docs
  ([#21](https://github.com/DAM-CTD-Software/ctdam/pull/21),
  [`0a6b59d`](https://github.com/DAM-CTD-Software/ctdam/commit/0a6b59d1ea2b0fc243dd6a2bf569d733e813eb2b))

### Continuous Integration

- Run tests in one thread to avoid weird test artifacts from parallel testing
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

### Documentation

- Added zenodo DOI badge to README ([#20](https://github.com/DAM-CTD-Software/ctdam/pull/20),
  [`ebe015e`](https://github.com/DAM-CTD-Software/ctdam/commit/ebe015e72278048c0d08ce8fd084eb25dac6bfb7))

- Correct github link resolving ([#21](https://github.com/DAM-CTD-Software/ctdam/pull/21),
  [`0a6b59d`](https://github.com/DAM-CTD-Software/ctdam/commit/0a6b59d1ea2b0fc243dd6a2bf569d733e813eb2b))

- Removed coverage badge which is not working
  ([#20](https://github.com/DAM-CTD-Software/ctdam/pull/20),
  [`ebe015e`](https://github.com/DAM-CTD-Software/ctdam/commit/ebe015e72278048c0d08ce8fd084eb25dac6bfb7))

- Replaced readme and index with markdown variant
  ([#21](https://github.com/DAM-CTD-Software/ctdam/pull/21),
  [`0a6b59d`](https://github.com/DAM-CTD-Software/ctdam/commit/0a6b59d1ea2b0fc243dd6a2bf569d733e813eb2b))

- Updated short description text ([#20](https://github.com/DAM-CTD-Software/ctdam/pull/20),
  [`ebe015e`](https://github.com/DAM-CTD-Software/ctdam/commit/ebe015e72278048c0d08ce8fd084eb25dac6bfb7))

### Features

- **entry**: Added a cli command that displays processing function descriptions
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **entry**: Added a config file to ctdam, that can save external modules
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **entry**: New cli command section that interacts with external functions
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **proc**: Added a method that returns an external functions docstring
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **proc**: Allow removal of external modules
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **proc**: Module addition method to add external functions
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **proc**: Neat output of newly added functions
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **proc**: Use an external functions description as 'info' attribute
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

### Testing

- **conv**: Handled syntax different between python 3.14.2 and 3.14.3
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **proc**: Test external module removal ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

- **proc**: Testing new module addition method
  ([#23](https://github.com/DAM-CTD-Software/ctdam/pull/23),
  [`f231186`](https://github.com/DAM-CTD-Software/ctdam/commit/f231186acdd838e29f7856d0cea5f0c0bb0de047))

## v1.2.0 (2026-03-26)

### Chores

- Reduce possible metadata errors for zenodo publishing
  ([#18](https://github.com/DAM-CTD-Software/ctdam/pull/18),
  [`72d7b9e`](https://github.com/DAM-CTD-Software/ctdam/commit/72d7b9e05ce4bc54bd557c9c60f03319554188a6))

- Update pyproject.toml to include netcdf dependencies
  ([#19](https://github.com/DAM-CTD-Software/ctdam/pull/19),
  [`cf3252b`](https://github.com/DAM-CTD-Software/ctdam/commit/cf3252bb0f7fd092da0e7b57bfe2d1422237b2e2))

### Continuous Integration

- **docs**: Fix plot html path ([#17](https://github.com/DAM-CTD-Software/ctdam/pull/17),
  [`074f165`](https://github.com/DAM-CTD-Software/ctdam/commit/074f165050877888c1f3b19e5722d3d42af750f5))

- **docs**: Run gh-pages when 'docs' was used in commit message
  ([#17](https://github.com/DAM-CTD-Software/ctdam/pull/17),
  [`074f165`](https://github.com/DAM-CTD-Software/ctdam/commit/074f165050877888c1f3b19e5722d3d42af750f5))

### Documentation

- Removed commented settings ([#17](https://github.com/DAM-CTD-Software/ctdam/pull/17),
  [`074f165`](https://github.com/DAM-CTD-Software/ctdam/commit/074f165050877888c1f3b19e5722d3d42af750f5))

- Replaced iframe in README with link to external plot page
  ([#17](https://github.com/DAM-CTD-Software/ctdam/pull/17),
  [`074f165`](https://github.com/DAM-CTD-Software/ctdam/commit/074f165050877888c1f3b19e5722d3d42af750f5))

### Features

- Add function to convert NMA Coordinates to decimal
  ([#19](https://github.com/DAM-CTD-Software/ctdam/pull/19),
  [`cf3252b`](https://github.com/DAM-CTD-Software/ctdam/commit/cf3252bb0f7fd092da0e7b57bfe2d1422237b2e2))

- Function to convert ctd data to netcdf format
  ([#19](https://github.com/DAM-CTD-Software/ctdam/pull/19),
  [`cf3252b`](https://github.com/DAM-CTD-Software/ctdam/commit/cf3252bb0f7fd092da0e7b57bfe2d1422237b2e2))

### Testing

- **parser**: Tests for to_netCDF function
  ([#19](https://github.com/DAM-CTD-Software/ctdam/pull/19),
  [`cf3252b`](https://github.com/DAM-CTD-Software/ctdam/commit/cf3252bb0f7fd092da0e7b57bfe2d1422237b2e2))

## v1.1.3 (2026-03-25)

### Bug Fixes

- **parser**: Propagate show_plot parameter also to create_main_html
  ([#16](https://github.com/DAM-CTD-Software/ctdam/pull/16),
  [`eac535a`](https://github.com/DAM-CTD-Software/ctdam/commit/eac535aff92e4b709c4e953a9ed982e9d4d2f6c4))

- **proc**: Adjust binning to allow bins below 1
  ([#16](https://github.com/DAM-CTD-Software/ctdam/pull/16),
  [`eac535a`](https://github.com/DAM-CTD-Software/ctdam/commit/eac535aff92e4b709c4e953a9ed982e9d4d2f6c4))

- **proc**: Cast bin_size to float to assure dot for splitting
  ([#16](https://github.com/DAM-CTD-Software/ctdam/pull/16),
  [`eac535a`](https://github.com/DAM-CTD-Software/ctdam/commit/eac535aff92e4b709c4e953a9ed982e9d4d2f6c4))

### Chores

- Added coverage dependency and configuration
  ([#14](https://github.com/DAM-CTD-Software/ctdam/pull/14),
  [`1d2dc87`](https://github.com/DAM-CTD-Software/ctdam/commit/1d2dc8747fd74f26dd4170b03434dd33a2d21aa6))

- Added coverage option that is missing for coverage-action
  ([#14](https://github.com/DAM-CTD-Software/ctdam/pull/14),
  [`1d2dc87`](https://github.com/DAM-CTD-Software/ctdam/commit/1d2dc8747fd74f26dd4170b03434dd33a2d21aa6))

### Continuous Integration

- Added python-coverage-comment-action for automatic coverage publishing
  ([#14](https://github.com/DAM-CTD-Software/ctdam/pull/14),
  [`1d2dc87`](https://github.com/DAM-CTD-Software/ctdam/commit/1d2dc8747fd74f26dd4170b03434dd33a2d21aa6))

- Split python-coverage-comment-action into two separate workflows
  ([#14](https://github.com/DAM-CTD-Software/ctdam/pull/14),
  [`1d2dc87`](https://github.com/DAM-CTD-Software/ctdam/commit/1d2dc8747fd74f26dd4170b03434dd33a2d21aa6))

- **docs**: Handled .html plot display in README and documentation
  ([#15](https://github.com/DAM-CTD-Software/ctdam/pull/15),
  [`d3f9cc7`](https://github.com/DAM-CTD-Software/ctdam/commit/d3f9cc79ef6c1205b2d4d1cda3c833f2dd4731b2))

### Documentation

- Added coverage badge ([#14](https://github.com/DAM-CTD-Software/ctdam/pull/14),
  [`1d2dc87`](https://github.com/DAM-CTD-Software/ctdam/commit/1d2dc8747fd74f26dd4170b03434dd33a2d21aa6))

- Fixed repo url and copyright year ([#15](https://github.com/DAM-CTD-Software/ctdam/pull/15),
  [`d3f9cc7`](https://github.com/DAM-CTD-Software/ctdam/commit/d3f9cc79ef6c1205b2d4d1cda3c833f2dd4731b2))

- Remove community info from zenodo settings
  ([#16](https://github.com/DAM-CTD-Software/ctdam/pull/16),
  [`eac535a`](https://github.com/DAM-CTD-Software/ctdam/commit/eac535aff92e4b709c4e953a9ed982e9d4d2f6c4))

- Updated docstrings ([#15](https://github.com/DAM-CTD-Software/ctdam/pull/15),
  [`d3f9cc7`](https://github.com/DAM-CTD-Software/ctdam/commit/d3f9cc79ef6c1205b2d4d1cda3c833f2dd4731b2))

- Updated README with more in-depth usage guides
  ([#15](https://github.com/DAM-CTD-Software/ctdam/pull/15),
  [`d3f9cc7`](https://github.com/DAM-CTD-Software/ctdam/commit/d3f9cc79ef6c1205b2d4d1cda3c833f2dd4731b2))

- Updated usage page with correct ctdam output and detailed Procedure usage
  ([#15](https://github.com/DAM-CTD-Software/ctdam/pull/15),
  [`d3f9cc7`](https://github.com/DAM-CTD-Software/ctdam/commit/d3f9cc79ef6c1205b2d4d1cda3c833f2dd4731b2))

- **vis**: Added example .html plot ([#15](https://github.com/DAM-CTD-Software/ctdam/pull/15),
  [`d3f9cc7`](https://github.com/DAM-CTD-Software/ctdam/commit/d3f9cc79ef6c1205b2d4d1cda3c833f2dd4731b2))

### Refactoring

- **parser**: Replaced CnvFile-specific export with general one from CTDData
  ([#14](https://github.com/DAM-CTD-Software/ctdam/pull/14),
  [`1d2dc87`](https://github.com/DAM-CTD-Software/ctdam/commit/1d2dc8747fd74f26dd4170b03434dd33a2d21aa6))

### Testing

- **parser**: Added test for output parser of GEOMAR ctd processing software
  ([#14](https://github.com/DAM-CTD-Software/ctdam/pull/14),
  [`1d2dc87`](https://github.com/DAM-CTD-Software/ctdam/commit/1d2dc8747fd74f26dd4170b03434dd33a2d21aa6))

- **parser**: Replaced dysfunctional test with new cnv export test
  ([#14](https://github.com/DAM-CTD-Software/ctdam/pull/14),
  [`1d2dc87`](https://github.com/DAM-CTD-Software/ctdam/commit/1d2dc8747fd74f26dd4170b03434dd33a2d21aa6))

- **proc**: Lower percentage of fitting bin sizes in binavg test
  ([#16](https://github.com/DAM-CTD-Software/ctdam/pull/16),
  [`eac535a`](https://github.com/DAM-CTD-Software/ctdam/commit/eac535aff92e4b709c4e953a9ed982e9d4d2f6c4))

- **proc**: Test binning in 0.1 dbar bins ([#16](https://github.com/DAM-CTD-Software/ctdam/pull/16),
  [`eac535a`](https://github.com/DAM-CTD-Software/ctdam/commit/eac535aff92e4b709c4e953a9ed982e9d4d2f6c4))

## v1.1.2 (2026-03-18)

### Bug Fixes

- **entry**: Avoid circular import in procedure_config_view
  ([#13](https://github.com/DAM-CTD-Software/ctdam/pull/13),
  [`90210bd`](https://github.com/DAM-CTD-Software/ctdam/commit/90210bddd755ad913d9764d5daad68f6471e02b6))

## v1.1.1 (2026-03-18)

### Bug Fixes

- Removed leading zeroes from station strings
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Catch runtime warning in binavg, that pops up constantly
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Correctly differentiate single or multiple return values
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Handle file_suffix option differently than the other arguments
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Output full external function name
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Removed obsolete array update, that crashed most modules
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Using numpydoc package for numpydoc docstring parsing
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

### Chores

- **deps**: Added numpydoc as dependency ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **docs**: Fixed link to github-pages documentation
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

### Continuous Integration

- Only run linting and testing when code chances detected
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

### Refactoring

- **proc**: Do not inherit from DataFile as long as not used
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Removed obsolete check with file_suffix being its own attribute
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Renamed exception for clarity ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

### Testing

- **proc**: Add testing of correct file_suffix behaviour
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

- **proc**: Update tests to use full external function names
  ([#12](https://github.com/DAM-CTD-Software/ctdam/pull/12),
  [`854c58b`](https://github.com/DAM-CTD-Software/ctdam/commit/854c58ba871bbac8fdb514d4ed85a4177712a61a))

## v1.1.0 (2026-03-16)

### Chores

- Fixed changelog format to allow auto-updating via PSR
  ([#7](https://github.com/DAM-CTD-Software/ctdam/pull/7),
  [`63bbd73`](https://github.com/DAM-CTD-Software/ctdam/commit/63bbd73597225896a39b2d5c32b25a313fe92eda))

- **deps**: Added tqdm for progress bar display in Casts
  ([#11](https://github.com/DAM-CTD-Software/ctdam/pull/11),
  [`a264130`](https://github.com/DAM-CTD-Software/ctdam/commit/a26413084e76bb56516b9a02af22c175110770fe))

### Continuous Integration

- Removed test code ([#8](https://github.com/DAM-CTD-Software/ctdam/pull/8),
  [`0f0f438`](https://github.com/DAM-CTD-Software/ctdam/commit/0f0f4382429e43faa8dfe6c6b7ce2e42bc18b6d9))

- **deps**: Bumped action dependencies
  ([`fc59721`](https://github.com/DAM-CTD-Software/ctdam/commit/fc59721b345dded19e10fefb976321b2027226d9))

- **docs**: Setting up deployment of github pages
  ([`fc59721`](https://github.com/DAM-CTD-Software/ctdam/commit/fc59721b345dded19e10fefb976321b2027226d9))

### Documentation

- Added badges to readme ([#10](https://github.com/DAM-CTD-Software/ctdam/pull/10),
  [`fbc1bdf`](https://github.com/DAM-CTD-Software/ctdam/commit/fbc1bdf1252dbc1fe614eb7eb3dd38e92ea1a423))

- Using short title for readme ([#10](https://github.com/DAM-CTD-Software/ctdam/pull/10),
  [`fbc1bdf`](https://github.com/DAM-CTD-Software/ctdam/commit/fbc1bdf1252dbc1fe614eb7eb3dd38e92ea1a423))

### Features

- **parser**: Casts class, that handles default actions on multiple files
  ([#11](https://github.com/DAM-CTD-Software/ctdam/pull/11),
  [`a264130`](https://github.com/DAM-CTD-Software/ctdam/commit/a26413084e76bb56516b9a02af22c175110770fe))

### Testing

- Default output of test template config is a CTDData object
  ([#11](https://github.com/DAM-CTD-Software/ctdam/pull/11),
  [`a264130`](https://github.com/DAM-CTD-Software/ctdam/commit/a26413084e76bb56516b9a02af22c175110770fe))

- **conv**: Use tmp output path to avoid influencing other tests
  ([#11](https://github.com/DAM-CTD-Software/ctdam/pull/11),
  [`a264130`](https://github.com/DAM-CTD-Software/ctdam/commit/a26413084e76bb56516b9a02af22c175110770fe))

- **parser**: New test for Casts ([#11](https://github.com/DAM-CTD-Software/ctdam/pull/11),
  [`a264130`](https://github.com/DAM-CTD-Software/ctdam/commit/a26413084e76bb56516b9a02af22c175110770fe))

## v1.0.2 (2026-03-13)

### Bug Fixes

- **entry**: Updated legacy import paths in cli
  ([#6](https://github.com/DAM-CTD-Software/ctdam/pull/6),
  [`9c15371`](https://github.com/DAM-CTD-Software/ctdam/commit/9c1537174c1abe5eb07f69ea939bd1878a65a28e))

### Code Style

- **entry**: Beautified gui imports ([#6](https://github.com/DAM-CTD-Software/ctdam/pull/6),
  [`9c15371`](https://github.com/DAM-CTD-Software/ctdam/commit/9c1537174c1abe5eb07f69ea939bd1878a65a28e))

### Continuous Integration

- Add filter to prevent rerunning ci on version update
  ([#4](https://github.com/DAM-CTD-Software/ctdam/pull/4),
  [`ca2adda`](https://github.com/DAM-CTD-Software/ctdam/commit/ca2addaba73120ff59025b7e6bac614d58dea79f))

- Added changelog generation ([#4](https://github.com/DAM-CTD-Software/ctdam/pull/4),
  [`ca2adda`](https://github.com/DAM-CTD-Software/ctdam/commit/ca2addaba73120ff59025b7e6bac614d58dea79f))

- Run pypi conditionally when build artifacts exist
  ([#5](https://github.com/DAM-CTD-Software/ctdam/pull/5),
  [`a723b24`](https://github.com/DAM-CTD-Software/ctdam/commit/a723b240b2b4ec663a5e748f4cad6a9a06243ae6))

## v1.0.1 (2026-03-13)

### Bug Fixes

- **proc**: Handled boundary effects in wfilter ([`be4b8e8`](https://github.com/DAM-CTD-Software/ctdam/commit/be4b8e855c4c6d39d3d8477a6b8419e9302a39d7))

### Chores

- Added zenodo integration ([`6ccd6b9`](https://github.com/DAM-CTD-Software/ctdam/commit/6ccd6b9ec1c5ad93fbd9420b546d54d6d2cc002b))

- Enabled auto-updating of version in .zenodo.json ([`6da1150`](https://github.com/DAM-CTD-Software/ctdam/commit/6da11508f975a03575b058a3f05207d1b96f3f4c))

### Continuous Integration

- Circumvent branch protection inside ci with a dedicated github app ([#3](https://github.com/DAM-CTD-Software/ctdam/pull/3), [`4154875`](https://github.com/DAM-CTD-Software/ctdam/commit/4154875c6c7d0fda85f303d97f7c43f04f217384))

- Need to initiate sbs_data git submodule for ci tests ([`f360d0c`](https://github.com/DAM-CTD-Software/ctdam/commit/f360d0c104c9797cf41b5ec927f0cb06245946a7))

- **docs**: Stop auto-building docs and pushing to pages ([`bc9d07e`](https://github.com/DAM-CTD-Software/ctdam/commit/bc9d07ec781ddc53451422259f26ed95783684ff))

### Documentation

- Added readthedocs configuration ([`38988f1`](https://github.com/DAM-CTD-Software/ctdam/commit/38988f1acafc866afeb879587cdf1013cf92644a))

- Fixed ctdam installation command in uv ([`4f0807e`](https://github.com/DAM-CTD-Software/ctdam/commit/4f0807e8e14fb39f5aac925e51ec08e3e2e53a30))

### Testing

- **proc**: Extended test to detect unpadded filtering ([`f95a3fd`](https://github.com/DAM-CTD-Software/ctdam/commit/f95a3fdb11af16451a87a06d0c55441cf141e6f7))

## v1.0.0 (2026-10-03)

- Initial Release ([migration from IOW Git server](https://github.com/DAM-CTD-Software/ctdam/blob/main/MIGRATION.md))
