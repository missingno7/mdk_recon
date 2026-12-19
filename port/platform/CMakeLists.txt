add_library(mdk-platform STATIC platform.c platform.h video_options.c gl.c gl.h gl_scene.c gl_api.h draw2d.c)
target_link_libraries(mdk-platform PUBLIC mdk-headers mdk-core SDL3::SDL3-shared)
if(UNIX)
    target_link_libraries(mdk-platform PRIVATE m)
endif()

target_sources(mdk-platform PRIVATE settings.c optvideo.c layout.c layout.h window.c wintime.c wininput.c winkeys.c
    surfaces.c movie.c movie_audio.c ddraw.c winvideo.c palette.c winsound.c
    d3d_init.c d3d_device.c d3d_execute.c d3d_overlay.c texture.c gfxtback.c optd3d.c)

if(MDK_BUILD_TESTS)
    add_executable(test_settings tests/settings.c)
    target_link_libraries(test_settings PRIVATE mdk-platform)
    file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/profile")
    add_test(NAME settings COMMAND test_settings)
    set_tests_properties(settings PROPERTIES WORKING_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/profile"
        ENVIRONMENT "MDK_USER_DIR=${CMAKE_CURRENT_BINARY_DIR}/profile")

    add_executable(test_platform tests/backend.c tests/movie_audio.c tests/render.c tests/options.c)
    target_link_libraries(test_platform PRIVATE mdk-platform)
    if(WIN32)
        foreach(test IN ITEMS test_platform test_settings)
            add_custom_command(TARGET ${test} POST_BUILD
                COMMAND ${CMAKE_COMMAND} -E copy_if_different $<TARGET_FILE:SDL3::SDL3-shared> $<TARGET_FILE_DIR:${test}>)
        endforeach()
    endif()
    if(MDK_GAME_DATA)
        add_test(NAME platform COMMAND test_platform "${MDK_GAME_DATA}")
    else()
        add_test(NAME platform COMMAND test_platform)
    endif()
    set_tests_properties(platform PROPERTIES ENVIRONMENT "SDL_VIDEODRIVER=dummy;SDL_AUDIODRIVER=dummy")
endif()
