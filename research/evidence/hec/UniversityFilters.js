                   
        /*           
            $('.container').on("change", 'select', function () {
            var selectedTypes = [];
            var DataObj = {};
            var discipline = $('#ctl00_ctl36_g_5ebffcc7_0029_4c44_bf5f_ec236b6e6e05_ctl00_Disc').val();
            var province =  $('#ctl00_ctl36_g_5ebffcc7_0029_4c44_bf5f_ec236b6e6e05_ctl00_Province').val();
            var city = $('#ctl00_ctl36_g_5ebffcc7_0029_4c44_bf5f_ec236b6e6e05_ctl00_City').val();
            var charter = $('#ctl00_ctl36_g_5ebffcc7_0029_4c44_bf5f_ec236b6e6e05_ctl00_Charter').val();
            var sector = $('#ctl00_ctl36_g_5ebffcc7_0029_4c44_bf5f_ec236b6e6e05_ctl00_Sector').val();
            var table = $(".university-content-control");
            //var trs = table.find('tr');
             
            table.hide();
 
            var filtered = table.filter(function (index, elem) {
                var tds = $(elem)
                if (discipline == "" && province == "" && city == "" && charter == "" && sector == "") {
                    return true;
                }
                if ($(elem).find('ul li:first').attr('sector').trim().toLowerCase().indexOf(sector.trim().toLowerCase()) != -1 && discipline == "" && province == "" && charter == "" && city == "") {
                    return true;
                    debugger;
                    
                    selectedTypes.push(sector.trim().toLowerCase());   
                }
                if ($(elem).find('ul li:first').attr('charteredby').trim().toLowerCase().indexOf(charter.trim().toLowerCase()) != -1 && discipline == "" && province == "" && sector == "" && city == "") {
                    return true;
                    selectedTypes.push(charter.trim().toLowerCase());
                    
                }
                if ($(elem).find('ul li:first').attr('discipline').trim().toLowerCase().indexOf(discipline.trim().toLowerCase()) != -1 && charter == "" && province == "" && sector == "" && city == "") {
                    return true;
                    selectedTypes.push(discipline.trim().toLowerCase());
                }
                if ($(elem).find('ul li:first').attr('province').trim().toLowerCase().indexOf(province.trim().toLowerCase()) != -1 && charter == "" && discipline == "" && sector == "" && city == "") {
                    return true;
                    selectedTypes.push(province.trim().toLowerCase());
                }
                if ($(elem).find('ul li:first').attr('city').trim().toLowerCase().indexOf(city.trim().toLowerCase()) != -1 && charter == "" && discipline == "" && sector == "" && province == "") {
                    return true;
                    selectedTypes.push(city.trim().toLowerCase());
                }
                if ($(elem).find('ul li:first').attr('sector').trim().toLowerCase().indexOf(sector.trim().toLowerCase()) != -1 &&
                $(elem).find('ul li:first').attr('charteredby').trim().toLowerCase().indexOf(charter.trim().toLowerCase()) != -1 &&
                $(elem).find('ul li:first').attr('discipline').trim().toLowerCase().indexOf(discipline.trim().toLowerCase()) != -1 &&
                $(elem).find('ul li:first').attr('province').trim().toLowerCase().indexOf(province.trim().toLowerCase()) != -1 &&
                $(elem).find('ul li:first').attr('city').trim().toLowerCase().indexOf(city.trim().toLowerCase()) != -1) {
                    return true;
                }
            })
 
            filtered.show();
		    // debugger;
		    TrigFilter();
		    		
		    

 
            if (filtered.length == 0) {
                return false;
            }
        });
        */