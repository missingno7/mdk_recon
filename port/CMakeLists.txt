cmake_minimum_required(VERSION 3.20)

project(mdk VERSION 0.1.2 LANGUAGES C)

# MDK native port (docs/ARCHITECTURE.md). Targets, each depending only on those above it:
#   mdk-core      byte readers, read-only game files; no SDL
#   mdk-game      the original game from mdk_recon (../src), adapted to native compilers; no SDL
#   mdk-platform  SDL3: window, presentation, events, time, sound, input; the original backend's replacements
#   mdk           the program (MDK_BUILD_APP)

option(MDK_BUILD_APP "Build the program (needs SDL3)" ON)
option(MDK_BUILD_TESTS "Build the tests" ON)
option(MDK_WERROR "Treat warnings as errors" OFF)
set(MDK_GAME_DATA "" CACHE PATH "Folder with the original game files (tests that need them are skipped when empty)")

set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release)
endif()

if(MSVC)
    add_compile_options(/W4 /utf-8)
    add_compile_definitions(_CRT_SECURE_NO_WARNINGS)
    if(MDK_WERROR)
        add_compile_options(/WX)
    endif()
else()
    add_compile_options(-Wall -Wextra -pedantic)
    if(MDK_WERROR)
        add_compile_options(-Werror)
    endif()
endif()

if(MDK_BUILD_TESTS)
    enable_testing()
endif()

add_library(mdk-core STATIC
    core/bytes.h
    core/files.c core/files.h
    core/bni.c core/bni.h
    core/picture.c core/picture.h)
target_include_directories(mdk-core PUBLIC .)
if(NOT WIN32)
    target_sources(mdk-core PRIVATE core/posix.c)
endif()

add_library(mdk-headers INTERFACE)
target_include_directories(mdk-headers INTERFACE include ../src/include)
target_compile_definitions(mdk-headers INTERFACE MDK_NATIVE)
if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(mdk-headers INTERFACE -funsigned-char)
    # src/include/win_types.h names Watcom's 64-bit integer type (MinGW also defines it).
    target_compile_definitions(mdk-headers INTERFACE "__int64=long long")
    # The game names its source files in memory messages (SOURCE in mdk.h). Name them from the
    # repository (..\mdksrc\main\memblock.c), not from the builder's folders.
    get_filename_component(MDK_SRC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../src" ABSOLUTE)
    target_compile_options(mdk-headers INTERFACE "-ffile-prefix-map=${MDK_SRC_DIR}/="
        "-ffile-prefix-map=${CMAKE_CURRENT_SOURCE_DIR}/=port/")
endif()
if(NOT WIN32)
    # The shared headers spell Win32 calling conventions; give them meaning elsewhere.
    target_compile_options(mdk-headers INTERFACE -include "${CMAKE_CURRENT_SOURCE_DIR}/include/posix_abi.h")
    find_library(MDK_LIBM m)
    if(MDK_LIBM)
        target_link_libraries(mdk-headers INTERFACE ${MDK_LIBM})
    endif()
endif()

# The shared game. The DirectX, window, input and sound backends live in mdk-platform.
add_library(mdk-game STATIC
    ../src/share/allocenm.c
    ../src/share/blit_scale.c
    ../src/share/cyl_coll.c
    ../src/share/derivs.c
    ../src/share/drawobj.c
    ../src/share/findhit.c
    ../src/share/flic.c
    ../src/share/float_raster_wrap.c
    ../src/share/gifread.c
    ../src/share/gifwrite.c
    game/loadbsp.c
    ../src/share/loadmats.c
    ../src/share/ray_test.c
    ../src/share/readbin.c
    game/setupob.c
    ../src/share/xform3d.c
    ../src/main/3d_sound.c
    ../src/main/abortcon.c
    ../src/main/bni.c
    game/entry.c
    ../src/main/chunks.c
    ../src/main/col_lut.c
    ../src/main/control.c
    ../src/main/debug.c
    ../src/main/demo.c
    ../src/main/draw_effect.c
    ../src/main/draw_scan.c
    ../src/main/draw_tri.c
    ../src/main/drawbsp.c
    ../src/main/endlev.c
    ../src/main/error.c
    ../src/main/fade.c
    ../src/main/fall_3d.c
    ../src/main/fan.c
    ../src/main/finish.c
    ../src/main/gamevars.c
    ../src/main/gf_text.c
    ../src/main/gfx_fade.c
    ../src/main/gfx_rect.c
    ../src/main/gfx_rle.c
    ../src/main/gfx_span.c
    ../src/main/hud.c
    ../src/main/input.c
    ../src/main/interbsp.c
    ../src/main/intro.c
    ../src/main/keys.c
    ../src/main/loading.c
    ../src/main/loadmto.c
    ../src/main/main.c
    game/mdkfopen.c
    ../src/main/mdkinit.c
    ../src/main/mem.c
    ../src/main/memblock.c
    ../src/main/message.c
    ../src/main/muse5.c
    ../src/main/optdispl.c
    ../src/main/opthelp.c
    ../src/main/options.c
    ../src/main/optjoy.c
    ../src/main/optkey.c
    ../src/main/optload.c
    ../src/main/optmenu.c
    ../src/main/optmouse.c
    ../src/main/optperf.c
    ../src/main/optsave.c
    ../src/main/optsound.c
    ../src/main/optutil.c
    ../src/main/password.c
    ../src/main/password_shift.c
    ../src/main/pause.c
    ../src/main/perfchec.c
    ../src/main/picture_frame.c
    ../src/main/processor.c
    ../src/main/readcfg.c
    game/savegame.c
    ../src/main/setup_stub.c
    ../src/main/soundset.c
    ../src/main/sprite_draw.c
    ../src/main/state_scale.c
    ../src/main/stats.c
    ../src/main/stream.c
    ../src/main/streamer.c
    ../src/main/strikean.c
    ../src/main/strmatch.c
    ../src/main/timer.c
    ../src/main/tr_alcmd.c
    ../src/main/tr_alien.c
    ../src/main/tr_alops.c
    ../src/main/tr_bull.c
    ../src/main/tr_damp.c
    ../src/main/tr_pick.c
    ../src/main/traverse.c
    ../src/main/trig.c
    game/movie/mve_context.c
    game/movie/mve_decode.c
    game/movie/mve_player.c
    game/movie/mve_setup.c
    game/movie/mve_storage.c
    game/find.c
    game/inasm.c
    game/pixels.c
    game/storage.c
)
target_link_libraries(mdk-game PUBLIC mdk-headers mdk-core)

# Keep launcher settings when the PC options menu regenerates its config.

if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
    # The original uses overlapping state views and relies on wrapping integer arithmetic.
    target_compile_options(mdk-game PRIVATE -fno-strict-aliasing -fwrapv
        -Wno-unused-parameter -Wno-unused-but-set-variable -Wno-unused-function
        -Wno-sign-compare -Wno-missing-field-initializers)
    # Newer compilers and C libraries also flag the original's unchecked reads, fixed-size
    # message buffers and a 32-byte key name table without terminators.
    include(CheckCCompilerFlag)
    foreach(flag -Wno-unused-result -Wno-format-overflow -Wno-unterminated-string-initialization)
        string(MAKE_C_IDENTIFIER "MDK_HAS${flag}" var)
        check_c_compiler_flag("${flag}" ${var})
        if(${var})
            target_compile_options(mdk-game PRIVATE ${flag})
        endif()
    endforeach()
endif()
if(CMAKE_C_COMPILER_ID STREQUAL "GNU")
    # GCC diagnoses a deliberate zero-byte PC memset and fixed-width model names.
    set_source_files_properties(../src/main/keys.c PROPERTIES COMPILE_OPTIONS -Wno-memset-transposed-args)
    # Alien opcode 159 with an operand above 2 passes an unset point, as the original does (GCC 11 flags it).
    set_source_files_properties(../src/main/tr_alcmd.c PROPERTIES COMPILE_OPTIONS -Wno-uninitialized)
    # mem.c keeps an unread word of the original storage layout (unknown_after_heap).
    set_source_files_properties(../src/main/mem.c PROPERTIES COMPILE_OPTIONS -Wno-unused-variable)
    set_source_files_properties(../src/share/allocenm.c PROPERTIES COMPILE_OPTIONS -Wno-stringop-truncation)
    # Number keys 6-0 fail the npickups check before indexing the five slots.
    set_source_files_properties(../src/main/tr_pick.c PROPERTIES COMPILE_OPTIONS -Wno-array-bounds)
    # Control flow through the script interpreter and other mode switches.
    target_compile_options(mdk-game PRIVATE -Wno-maybe-uninitialized)
endif()

# The shared sources use short names for some members. Include the owning
# records before any user header, and scope ambiguous names to their readers.
get_target_property(game_sources mdk-game SOURCES)
foreach(source IN LISTS game_sources)
    if(source MATCHES "^[.][.]/src/")
        get_filename_component(unit "${source}" NAME_WE)
        set_property(SOURCE "${source}" APPEND PROPERTY COMPILE_DEFINITIONS MDK_SHARED_UNIT "MDK_UNIT_${unit}")
        if(MSVC)
            set_property(SOURCE "${source}" APPEND PROPERTY COMPILE_OPTIONS /FIfields.h)
        else()
            set_property(SOURCE "${source}" APPEND PROPERTY COMPILE_OPTIONS -include fields.h)
        endif()
    endif()
endforeach()

if(MDK_BUILD_TESTS)
    add_executable(test_mdk_game tests/test_game.c)
    target_link_libraries(test_mdk_game PRIVATE mdk-game)
    add_test(NAME game_native COMMAND test_mdk_game)
    if(MDK_GAME_DATA)
        add_test(NAME game_native_data COMMAND test_mdk_game "${MDK_GAME_DATA}")
    endif()
endif()

if(MDK_BUILD_APP)
    # SDL3: -DSDL3_DIR=<prefix>/lib/cmake/SDL3, or the environment variable MDK_SDL3_DIR, or CMAKE_PREFIX_PATH.
    if(NOT SDL3_DIR AND DEFINED ENV{MDK_SDL3_DIR})
        set(SDL3_DIR "$ENV{MDK_SDL3_DIR}")
    endif()
    find_package(SDL3 3.2 REQUIRED CONFIG COMPONENTS SDL3-shared)

    # SDL3 platform layer, including the replacements of the original's Windows and DirectX backend.
    add_subdirectory(platform)

    configure_file(packaging/version.h.in generated/mdk_version.h @ONLY)
    add_executable(mdk app/main.c)
    target_include_directories(mdk PRIVATE "${CMAKE_CURRENT_BINARY_DIR}/generated")
    target_link_libraries(mdk PRIVATE mdk-game mdk-platform mdk-game)
    set_target_properties(mdk PROPERTIES OUTPUT_NAME mdk)
    if(MINGW)
        target_link_options(mdk PRIVATE -static $<$<CONFIG:Release>:-s>)
    endif()
    if(WIN32)
        enable_language(RC)
        configure_file(packaging/version.rc.in generated/version.rc @ONLY)
        target_sources(mdk PRIVATE "${CMAKE_CURRENT_BINARY_DIR}/generated/version.rc")
        add_custom_command(TARGET mdk POST_BUILD
            COMMAND ${CMAKE_COMMAND} -E copy_if_different $<TARGET_FILE:SDL3::SDL3-shared> $<TARGET_FILE_DIR:mdk>)
    endif()

    if(MINGW AND CMAKE_SIZEOF_VOID_P EQUAL 8)
        # Windows treats mdk.exe and README.txt as the retail MDK.EXE and ReadMe.txt.
        # Keep the whole release together one level below the game data.
        configure_file(packaging/README.txt.in generated/README.txt @ONLY)
        install(TARGETS mdk RUNTIME DESTINATION mdk-port)
        install(FILES "$<TARGET_FILE:SDL3::SDL3-shared>" "${CMAKE_CURRENT_BINARY_DIR}/generated/README.txt"
                LICENSE THIRD_PARTY.md DESTINATION mdk-port)

        set(CPACK_GENERATOR ZIP)
        set(CPACK_PACKAGE_FILE_NAME "mdk-port-${PROJECT_VERSION}-win64")
        set(CPACK_INCLUDE_TOPLEVEL_DIRECTORY OFF)
        include(CPack)
    elseif(UNIX AND NOT APPLE AND CMAKE_SIZEOF_VOID_P EQUAL 8)
        # Linux: the release folder carries the SDL library it was built with and
        # finds it beside the program (RUNPATH $ORIGIN).
        target_link_options(mdk PRIVATE $<$<CONFIG:Release>:-s>)
        set_target_properties(mdk PROPERTIES INSTALL_RPATH "$ORIGIN")
        configure_file(packaging/README-linux.txt.in generated/README.txt @ONLY)
        install(TARGETS mdk RUNTIME DESTINATION mdk-port)
        install(FILES "$<TARGET_FILE:SDL3::SDL3-shared>" DESTINATION mdk-port RENAME libSDL3.so.0)
        install(FILES "${CMAKE_CURRENT_BINARY_DIR}/generated/README.txt" LICENSE THIRD_PARTY.md
                DESTINATION mdk-port)

        set(CPACK_GENERATOR TGZ)
        set(CPACK_PACKAGE_FILE_NAME "mdk-port-${PROJECT_VERSION}-linux-x86_64")
        set(CPACK_INCLUDE_TOPLEVEL_DIRECTORY OFF)
        include(CPack)
    endif()
endif()

if(MDK_BUILD_TESTS)
    add_executable(test_core tests/test_core.c)
    target_link_libraries(test_core PRIVATE mdk-core)
    add_test(NAME core COMMAND test_core)
    if(MDK_GAME_DATA)
        add_test(NAME game_data COMMAND test_core "${MDK_GAME_DATA}")
        if(MDK_BUILD_APP)
            add_executable(test_movie tests/test_movie.c)
            target_link_libraries(test_movie PRIVATE mdk-platform mdk-game mdk-platform mdk-game)
            add_test(NAME movie_playback COMMAND test_movie "${MDK_GAME_DATA}")
            set_tests_properties(movie_playback PROPERTIES TIMEOUT 20
                ENVIRONMENT "SDL_VIDEODRIVER=dummy;SDL_AUDIODRIVER=dummy")

            add_executable(test_play tests/test_play.c)
            target_link_libraries(test_play PRIVATE mdk-game mdk-platform mdk-game)
            file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/play/SAVES")
            add_test(NAME new_game COMMAND test_play "${MDK_GAME_DATA}")
            set_tests_properties(new_game PROPERTIES TIMEOUT 90
                WORKING_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/play"
                ENVIRONMENT "SDL_VIDEODRIVER=dummy;SDL_AUDIODRIVER=dummy;mdk_cfg=MDK.CFG")

            set(MDK_SOAK_FRAMES 0 CACHE STRING "Active traversal frames per level (3000..100000, 0 disables)")
            if(NOT MDK_SOAK_FRAMES STREQUAL "0")
                if(NOT MDK_SOAK_FRAMES MATCHES "^[0-9]+$" OR MDK_SOAK_FRAMES LESS 3000 OR MDK_SOAK_FRAMES GREATER 100000)
                    message(FATAL_ERROR "Use MDK_SOAK_FRAMES=0 or 3000..100000 for full input coverage")
                endif()
                set(MDK_SOAK_DIR "${CMAKE_CURRENT_BINARY_DIR}/soak" CACHE PATH "Disposable soak output")
                add_executable(test_soak tests/test_soak.c)
                target_link_libraries(test_soak PRIVATE mdk-game mdk-platform mdk-game)
                if(WIN32)
                    add_custom_command(TARGET test_soak POST_BUILD
                        COMMAND ${CMAKE_COMMAND} -E copy_if_different $<TARGET_FILE:SDL3::SDL3-shared> $<TARGET_FILE_DIR:test_soak>)
                endif()
                file(MAKE_DIRECTORY "${MDK_SOAK_DIR}/shots")
                foreach(level RANGE 1 6)
                    set(work "${MDK_SOAK_DIR}/user/level${level}")
                    file(MAKE_DIRECTORY "${work}/SAVES")
                    add_test(NAME soak_${level} COMMAND test_soak "${MDK_GAME_DATA}" ${level}
                        "${MDK_SOAK_FRAMES}" "${MDK_SOAK_DIR}/shots")
                    set_tests_properties(soak_${level} PROPERTIES TIMEOUT 300 LABELS soak
                        WORKING_DIRECTORY "${work}"
                        ENVIRONMENT "SDL_VIDEODRIVER=dummy;SDL_AUDIODRIVER=dummy;mdk_cfg=MDK.CFG;MDK_USER_DIR=${MDK_SOAK_DIR}/user")
                endforeach()
            endif()

            # Run the original intro and check that control reaches the front menu.
            add_test(NAME program_headless COMMAND "${CMAKE_COMMAND}"
                "-DAPP=$<TARGET_FILE:mdk>" "-DDATA=${MDK_GAME_DATA}"
                -P "${CMAKE_CURRENT_SOURCE_DIR}/tests/headless.cmake")
            set_tests_properties(program_headless PROPERTIES TIMEOUT 30
                ENVIRONMENT "SDL_VIDEODRIVER=dummy;SDL_AUDIODRIVER=dummy;MDK_USER_DIR=${CMAKE_CURRENT_BINARY_DIR}/user")
        endif()
    endif()
endif()
