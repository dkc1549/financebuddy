document.addEventListener("DOMContentLoaded", () => {
  const scrollToTopBtn = document.getElementById("scrollToTop");
  const toggleButton = document.getElementById("navbar-toggle");
  const navLinks = document.getElementById("nav-links");
  const faqItems = document.querySelectorAll(".faq-item");
  const teamMembers = document.querySelectorAll(".team-member");

  window.onscroll = function () {
    if (
      document.body.scrollTop > 100 ||
      document.documentElement.scrollTop > 100
    ) {
      scrollToTopBtn.style.display = "block";
    } else {
      scrollToTopBtn.style.display = "none";
    }
  };

  scrollToTopBtn.onclick = function () {
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  // Toggle navbar on button click
  toggleButton.addEventListener("click", () => {
    navLinks.classList.toggle("active");
  });

  // Close navbar when a link is clicked
  navLinks.addEventListener("click", (event) => {
    if (event.target.tagName === "A") {
      navLinks.classList.remove("active");
    }
  });

  teamMembers.forEach((member) => {
    member.addEventListener("mouseenter", () => {
      member.style.transform = "translateY(-10px)";
    });

    member.addEventListener("mouseleave", () => {
      member.style.transform = "translateY(0)";
    });
  });

  faqItems.forEach((item) => {
    const question = item.querySelector(".faq-question");
    question.addEventListener("click", () => {
      // Close all open answers
      faqItems.forEach((i) => {
        if (i !== item) {
          i.classList.remove("active");
        }
      });

      // Toggle the current answer
      item.classList.toggle("active");
    });
  });
});
