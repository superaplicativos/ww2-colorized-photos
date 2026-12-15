/* Before the Number archive: template behaviours (Videograph by Colorlib) + YouTube popups with start time */
'use strict';
(function ($) {
  $(window).on('load', function () {
    $('#preloder').delay(150).fadeOut('slow');
    $('.portfolio__filter li').on('click', function () { $('.portfolio__filter li').removeClass('active'); $(this).addClass('active'); });
    if ($('.portfolio__gallery').length) mixitup(document.querySelector('.portfolio__gallery'));
    if ($('.work__gallery').length) $('.work__gallery').masonry({ itemSelector: '.work__item', columnWidth: '.grid-sizer', gutter: 10 });
  });
  $('.set-bg').each(function () { $(this).css('background-image', 'url(' + $(this).data('setbg') + ')'); });
  $('.mobile-menu').slicknav({ prependTo: '#mobile-menu-wrap', allowParentLinks: true });
  $('.hero__slider').owlCarousel({ loop: true, dots: true, mouseDrag: false, animateOut: 'fadeOut', animateIn: 'fadeIn', items: 1, margin: 0, smartSpeed: 1200, autoplay: true, autoplayTimeout: 6500 });
  $('.hero__slider .owl-dot').each(function () { var i = $(this).index() + 1; $(this).html(i < 10 ? '0' + i : i); });
  $('.latest__slider').owlCarousel({ loop: true, margin: 0, items: 3, dots: true, dotsEach: 2, smartSpeed: 1200, autoplay: true,
    responsive: { 992: { items: 3 }, 768: { items: 2 }, 320: { items: 1 } } });
  $('.video-popup').magnificPopup({ type: 'iframe', iframe: { patterns: { youtube: { index: 'youtube.com/',
    id: function (url) { var m = url.match(/[?&]v=([^&]+)/), t = url.match(/[?&]t=(\d+)/); return m ? m[1] + '?autoplay=1&rel=0' + (t ? '&start=' + t[1] : '') : null; },
    src: 'https://www.youtube.com/embed/%id%' } } } });
  $('.counter_num').each(function () { $(this).prop('Counter', 0).animate({ Counter: $(this).text() }, { duration: 3000, easing: 'swing', step: function (n) { $(this).text(Math.ceil(n)); } }); });
})(jQuery);
