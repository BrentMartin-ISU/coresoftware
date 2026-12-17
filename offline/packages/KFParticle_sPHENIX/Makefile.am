AUTOMAKE_OPTIONS = foreign

lib_LTLIBRARIES = \
  libkfparticle_sphenix_io.la \
  libkfparticle_sphenix.la

AM_CPPFLAGS = \
  -I$(includedir) \
  -isystem$(OFFLINE_MAIN)/include \
  -isystem$(ROOTSYS)/include \
  -DHomogeneousField

AM_LDFLAGS = \
  -L$(libdir) \
  -L$(OFFLINE_MAIN)/lib \
  `root-config --libs`

# The package's files are found, not listed: a new .h or .cc is built and installed as soon as it is in this folder.
# A class with a LinkDef.h goes to the _io library with its dictionary, everything else to the main library.
HEADERS_FOUND = $(notdir $(wildcard $(srcdir)/*.h))
SOURCES_FOUND = $(filter-out testexternals.cc %_Dict.cc,$(notdir $(wildcard $(srcdir)/*.cc)))
IO_CLASSES = $(patsubst %LinkDef.h,%,$(filter %LinkDef.h,$(HEADERS_FOUND)))

pkginclude_HEADERS = $(filter-out %LinkDef.h,$(HEADERS_FOUND))

ROOTDICTS = $(IO_CLASSES:=_Dict.cc)

IO_OBJECTS = $(IO_CLASSES:=.lo) $(ROOTDICTS:.cc=.lo)
MAIN_OBJECTS = $(filter-out $(IO_OBJECTS),$(SOURCES_FOUND:.cc=.lo))

pcmdir = $(libdir)
# more elegant way to create pcm files (without listing them)
nobase_dist_pcm_DATA = $(ROOTDICTS:.cc=_rdict.pcm)

# automake can't read a found list, so the objects are linked through LIBADD; the EXTRA source (never built) only
# tells it to link as C++
libkfparticle_sphenix_io_la_SOURCES =
nodist_EXTRA_libkfparticle_sphenix_io_la_SOURCES = cxx.cc
libkfparticle_sphenix_io_la_DEPENDENCIES = $(IO_OBJECTS)

libkfparticle_sphenix_la_SOURCES =
nodist_EXTRA_libkfparticle_sphenix_la_SOURCES = cxx.cc
libkfparticle_sphenix_la_DEPENDENCIES = $(MAIN_OBJECTS) libkfparticle_sphenix_io.la

libkfparticle_sphenix_io_la_LIBADD = \
  $(IO_OBJECTS) \
  -lcentrality \
  -lKFParticle \
  -lphool

libkfparticle_sphenix_la_LIBADD = \
  $(MAIN_OBJECTS) \
  libkfparticle_sphenix_io.la \
  -lcalo_io \
  -lcalotrigger \
  -lCLHEP \
  -lffarawobjects \
  -lfun4all \
  -lg4eval \
  -lphhepmc \
  -lqautils

# Rule for generating table CINT dictionaries.
%_Dict.cc: %.h %LinkDef.h
	rootcint -f $@ @CINTDEFS@ $(DEFAULT_INCLUDES) $(AM_CPPFLAGS) $^

# the headers each object was built from, so changing one rebuilds it (automake does this only for listed sources)
-include $(wildcard $(DEPDIR)/*.Plo)

# keep the generated dictionary source: make deletes a file it only found through pattern rules
.SECONDARY: $(ROOTDICTS)

#just to get the dependency
%_Dict_rdict.pcm: %_Dict.cc ;

################################################
# linking tests

noinst_PROGRAMS = \
  testexternals \
  testexternals_io

BUILT_SOURCES = testexternals.cc

testexternals_SOURCES = testexternals.cc
testexternals_LDADD = libkfparticle_sphenix.la

testexternals_io_SOURCES = testexternals.cc
testexternals_io_LDADD = libkfparticle_sphenix_io.la

testexternals.cc:
	echo "//*** this is a generated file. Do not commit, do not edit" > $@
	echo "int main()" >> $@
	echo "{" >> $@
	echo "  return 0;" >> $@
	echo "}" >> $@

clean-local:
	rm -f *Dict* $(BUILT_SOURCES) *.pcm
