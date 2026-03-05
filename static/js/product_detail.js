document.addEventListener('DOMContentLoaded', function() {
  const gallery = document.getElementById('productGallery');
  let carousel;

  if (gallery && window.bootstrap) {
    carousel = new bootstrap.Carousel(gallery, {
      interval: false,
      ride: false
    });
  }

  const thumbs = document.querySelectorAll('.gallery-thumb');
  thumbs.forEach((thumb, idx) => {
    thumb.addEventListener('click', function() {
      if (carousel) {
        carousel.to(idx);
      }
      thumbs.forEach(el => el.classList.remove('active'));
      thumb.classList.add('active');
    });
  });
  if (thumbs.length > 0) {
    thumbs[0].classList.add('active');
  }

  const colorButtons = document.querySelectorAll('.color-circle-btn');
  const colorBlocks = document.querySelectorAll('.color-models-block');

  colorButtons.forEach(function(btn) {
    const hex = btn.getAttribute('data-color-hex') || '#dddddd';
    const fill = btn.querySelector('.color-circle-fill');
    if (fill) {
      fill.style.backgroundColor = hex;
    }
  });

  if (colorButtons.length && colorBlocks.length) {
    colorButtons.forEach(function(btn) {
      btn.addEventListener('click', function() {
        const color = btn.getAttribute('data-color');

        colorButtons.forEach(function(b) {
          b.classList.remove('active');
        });
        btn.classList.add('active');

        colorBlocks.forEach(function(block) {
          if (block.getAttribute('data-color-block') === color) {
            block.style.display = '';
          } else {
            block.style.display = 'none';
          }
        });
      });
    });
  }
});

const reviewBtn = document.getElementById('scroll-to-review-form');
const reviewForm = document.getElementById('review-form-block');

if (reviewBtn && reviewForm) {
  reviewBtn.addEventListener('click', function(e) {
    e.preventDefault();
    reviewForm.classList.remove('d-none');
    reviewForm.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
}

if (reviewForm && window.location.hash === '#review') {
  reviewForm.classList.remove('d-none');
}