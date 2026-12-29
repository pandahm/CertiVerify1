document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("certificateForm");

    if (form) {
        form.addEventListener("submit", function (event) {
            const studentName =
                document.getElementById("student_name").value.trim();

            const course =
                document.getElementById("course").value.trim();

            if (!studentName || !course) {
                event.preventDefault();
                alert("Please enter student name and course.");
            }
        });
    }

    const certificateInput =
        document.getElementById("certificate_id");

    if (certificateInput) {
        certificateInput.addEventListener("input", function () {
            this.value = this.value.toUpperCase();
        });
    }
});