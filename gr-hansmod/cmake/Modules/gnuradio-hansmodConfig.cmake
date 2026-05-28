find_package(PkgConfig)

PKG_CHECK_MODULES(PC_GR_HANSMOD gnuradio-hansmod)

FIND_PATH(
    GR_HANSMOD_INCLUDE_DIRS
    NAMES gnuradio/hansmod/api.h
    HINTS $ENV{HANSMOD_DIR}/include
        ${PC_HANSMOD_INCLUDEDIR}
    PATHS ${CMAKE_INSTALL_PREFIX}/include
          /usr/local/include
          /usr/include
)

FIND_LIBRARY(
    GR_HANSMOD_LIBRARIES
    NAMES gnuradio-hansmod
    HINTS $ENV{HANSMOD_DIR}/lib
        ${PC_HANSMOD_LIBDIR}
    PATHS ${CMAKE_INSTALL_PREFIX}/lib
          ${CMAKE_INSTALL_PREFIX}/lib64
          /usr/local/lib
          /usr/local/lib64
          /usr/lib
          /usr/lib64
          )

include("${CMAKE_CURRENT_LIST_DIR}/gnuradio-hansmodTarget.cmake")

INCLUDE(FindPackageHandleStandardArgs)
FIND_PACKAGE_HANDLE_STANDARD_ARGS(GR_HANSMOD DEFAULT_MSG GR_HANSMOD_LIBRARIES GR_HANSMOD_INCLUDE_DIRS)
MARK_AS_ADVANCED(GR_HANSMOD_LIBRARIES GR_HANSMOD_INCLUDE_DIRS)
