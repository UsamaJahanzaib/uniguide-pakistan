$(function() {
    /* ----------------------------------------------------------
    // CHAINED SELECT
    ---------------------------------------------------------- */
    $("#cid").chained("#city");
    $("#auid").chained("#fid");
});

/* ----------------------------------------------------------
// RE-ACTIVATE MAGNIFIC POPUP
---------------------------------------------------------- */
function activatePopupAJAXModal() {
    jQuery('.popup-modal-link').magnificPopup({
        type: 'inline',
        mainClass: 'mfp-zoom-in',
        preloader: false
    });
}

/* ----------------------------------------------------------
// AJAX CALL TO PROGRAM-FINDER: ADMISSIONS DATES
---------------------------------------------------------- */
function programFinderFeeStructureAJAXcall() {
    var pfFSfid = $('#pf-form #fid').find(":selected").val();
    var pfFSauid = $('#pf-form #auid').find(":selected").val();
    var pfFScity = $('#pf-form #city').find(":selected").val();
    var pfFScid = $('#pf-form #cid').find(":selected").val();

    if (((pfFSfid > 0) && (pfFSfid != null) && (pfFSfid != undefined)) || ((pfFSauid > 0) && (pfFSauid != null) && (pfFSauid != undefined))) {
        $('#programfinderoutput').html("<div class='txt-center M-B-25'><img src='graphics/loading-gif.gif' class='box-center' alt='Loading' /><br><strong>Loading...</strong></div>");
        $.ajax({
            url: "programs/program-finder-fee-structure.php?f="+pfFSfid+"&au="+pfFSauid+"&pc="+pfFScity+"&cl="+pfFScid
        }).done(function(data) { 

            $('#programfinderoutput').html(data);

            activatePopupAJAXModal();
            ScrollTrigger.refresh();
        });
    }
    else {
        $('#programfinderoutput').html("<div class='txt-center'>Please Select a Faculty and/or Academic Unit!</div>");
        return false;
    }
}

$("#pf-button").click(function(){
    programFinderFeeStructureAJAXcall();
});