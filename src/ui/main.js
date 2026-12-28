// Install the startup fallback before editor initialization begins.
const finishStartup = (() => {
    const splash = document.querySelector('.startup');
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    const started = performance.now();
    let finishing = false;
    function finish() {
        if (finishing) return;
        finishing = true;
        clearTimeout(deadline);
        const delay = motion.matches ? 0 : Math.max(0, 650 - (performance.now() - started));
        setTimeout(() => {
            document.body.classList.remove('starting');
            document.dispatchEvent(new Event('startupfinished'));
            splash.classList.add('leaving');
            setTimeout(() => splash.remove(), motion.matches ? 0 : 240);
        }, delay);
    }
    const deadline = setTimeout(finish, 6000);
    return finish;
})();

const imgIds = {
    "editor": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAEQUlEQVR4nO2cTahVVRTHr0FKGpETDZvYpN5r4iCnfUBNNGqik1AqqEYZlHMNqlGG5sA0sEIhDQILaqQO8jWLoJFFk6Ampmj5WRHv7y/uuZfHq87e55zr/jr3rR9ceIN39lp7vf32f6+19rmDgWEYhmEYhmEYhmEYRnuAZR1+3egKsALpPaSrSH8iHQbu6DyQ4QdpHzdv8q+PdLDhMaMLwG1Iv9cE+kqngQw/wMz/gjwK9OWGR40uANsdgZ7rNJAxwf48CvTehkeNLiB9XRto2NZpIKNRCK86Aj3jedToAjDr2DauDf8InQYz3JgQJgITwmSBPuPYn7dPfc0EWI90Emke6RywI4MQzk445iqkD5D+GH8ODOsog9IYO/p9zcS3JMwIJxZCpPdrxjs8KA2kQ47JnwhuC7aFzgiRrjv+Q4IvlIkBnq51cjT5T4Pbk/Y6bO2b0P9lw0KUY8yLwL2h5zCJk/cgXXAGGp7sgxAi7fcsllNZz+bjlfCFx8EjfckIGWnMj54F81rYmXRzbocnyD8Bd/UpIwQeQvrbMf5fwIZwM2nv1Gx1DKp3SsCjiUujZwKNv8uzeM4mbZON+3TfeRx6o68ZIaOt6SvP3N4NYaedM9IejyPfArf3uTQK3Oc5hQyNbQ5ly+fEI1XmV+/EdeD+aSiNAs96FtN5YG1Ie/81fjfSzx5lfmGaSqNIxz3B/jy0vbaGP4tmOJEQTrCwXoxh9DlPkH8F1gQ3WkBpFHi4Yat8YDBV4jDI1yNEeju6+Lc47kxUX+hTj3AYSKRvPDF4M4SR3SUc4MncIxwnaDeiJGjAxlJSUhILocOHlz2L7hdgdYwiy6tRZlNwj7BFEe1ouImNBjyZurdGpB5hZz9gbZWwuBdgt4NBVfB2F8LXRZtJoh7hrQA8VZ226uNzrM+BnskphLEDXczWQYQeYcStY1NvxZAChDCaGJZ0vEOaK+HWaJTj3cLg8/Ov50xYKOTWaIuE5bEQE60/WiVIwSng1miLFPyt3heVKCEjbC4qLQ9nDJ7PUSYlsxAmLZMuGJU+SV34J6MQtij8vzQVrSwyC2G2Vtai5qxSNGfJKIRZm7MLTkjvpLhuQCYhbCH+we8TZr1AQ54eYVNHaX8s2y6HHox9JYwMQljUlbBFTr0S65IjGYSwyEuOi4osX8a4tkvqyzLNRbSdoW2Gvoj+RB9Ko8PLi54Fc7qIl0QbXq04UsLrEy3sXXLYu1TEqxUtXhY62oceobOjBFsHJTHe487WnD4e70OP0PGVQeW9/rZovz5R/btJPwDP9KVHCCyvgi39Vq3u4c8hq3IlQgGl0SUBhfQIpx4K6RFONfiFMHyRfalCAT3CJQEmhIkCLRPCVIGeMyFME+jLKTPCJQt1X1AyDL4JYfBAf1gT6AOBzRjAnUgfV52O0ecjYKVFJmYDmCkv6hiGYRiGYRiGYRiGMQjMP/4Yv/FE4HhAAAAAAElFTkSuQmCC",
    "settings": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAHHUlEQVR4nO2dSYwVRRiAW2VkdePgimhERcCDC8OAoERjhAgHEGUOGhENmxoECS7oRZBF2YJeNCKMLC6IQUBREy8KDsaDxhhAogk7iBuKxoXFz5TzT/JsuupVdVdP93vT34m811X1/0VP1V//Ui8ICgoKCgoKCgoKSgBOBZ4B9gP7gDnqs9JnCjwgExtmjo++qxrgQuBa27dS3uIw+yzbtgV6A12D1gJQA6wsmazdQJ1FGx01ZdpeB+wteX4F0CaodoCpEZO1A2hnaFNnmOhaQ7v2wK6INg8H1Q7wgWbCHtU83wnYaJho9V0nTdtpmjYbgmoHeEWj/DFgBtAT6AHcAcyVpaUc6pl5wEhp2wuYKX1GsSSodoB6suf2oNqh6W3LmsuDagcYkfUsA8ODSkUsg/HADYZnzgW2ZT3LwFYli0HOG4H7gb5BngDmhxRZBXQIPTNEc+jICiXLkJCMHYDVoecWBHnAYON+DUwC7gPWkV/WAvcCk0XmKPrkYaLHUf2My8NED6T6GRDkAVmTfXMAeBV4CBgEXAqcJX6PNvLvbsAtwETgtZT2gNeDvCCbiG59c+Ew8HzcNRE4SVkKwELgZ5KzRflLgjyhHDUeFPsNON+TPB2BB+UvIy4Tg7wh1oUPGjzLpZxSs4CjMWQZFeQNYL2jEsc1n/+Thjkljn/Xw9LaIE8AQx0V+BDoBxzRfL9ZrbcpyHkasMZR1mFBHpBjtctu/3JzVARYZHjurpTkPRl4yUFeFZ05Jw1ZooSrkc3uPWCpcjOK3/c2xz/H5UrRkn6VifaDQcGOKemjrJMXHX0jI8TzWC8+dRXAmFIulOYqWGmMLy7vRMXqgAmGNjO8KXHiuKeITElZ7kugrh6E2QGcaVD4S027P4CLvSiiX7O/8aBfFx/CqJSAJBwpZ0UANxnar0qshHnsWsOmbMtVPgRRORF7EgixwHKctwx9aH3cPpB4Y1x2ecuYkmPtzhhCHNQtGWGAS4A/Nf18oZaYICWA04HvYi6Jfm1+lXcBPGaILEcx2XGMmYa+xnhVyC7fRIc6ZT5iykXxIdDTlsL8qt6UGMflfYa/jjNS3hgPWer2VFpylAqk8i5sWBSz/7sNfc7zr9H/xn7BUrfuacrhOtEDEhwmPtX0+XeaqQJAf0vdeqYlg2sCzMEkmxdNJqXO6bTer0Yn2PQ/Weg3Mi0ZXE2hlR7GWWboXzn1G4GxvpPRI6LgUcz1OaZuw7Cxqad6GOsCCQSUQ3n6zvOj4X/jKsuqHDt1iZU+nEoqrWATdgzyNO4TluM1+nLuSP6JDSqLtU/icUM1I65c5knpsVQG8WtqNDUjtpztaaIbqSzca2pivsnNtPU00YeoLA7EUTJJjkRrnei9lbp0fEJlMTvuZjgn5pvtazMcQ2Xgp8BUzLvaMkU7pQz2NNFPWo632dfBxcG8+1hSGPzFDEPetahysjQOLF2A33N6YNmVyoElJIiqlGqJI/iKMkfwTbK0+D6CmyI9zcz3OaZOEFViVo4fEzqV+knGUhTr/GoUy6lUn5YMcdyk/RMkuHyWkZt0gKVuV6YlQ6kwKnHGhudi9n9Pho5/26SaHmnK4RrKOuwaeqLJO7g/w1DWL5a6zUpLjubg7OOOwVmn4nZgdobBWRVsteWYeBb9JqknSDf43iHdoBvwl6afz3OabrAn7l6URgLNQstx1mSYQLMg4akwedoBcA3JOFquAhW42dD+jcRKmMeui1kNUEpvX1fyJGWnStHV9K8qrL4yJDlelFgJ85LxrQf9/FwhVOaUZsu7UX4B4AFDm+leFND/B2/ITdpuiVNpiiSiN8ilJcqeHi5J2rasDCWid5ZTZBR7UkxEV4eixY5lcMNU4owk3y+Wmp1JLXY/kyo7CF0OVY6GktIKVVOo484UJ1mVd7hsdi1TWlEO4Fbc2KgsCUNecmOKxUJvV2SxUDNyS4ALxw2f16ZkXWyv6PI3BTAaPyxNwbJ4NqYJNzrIG7IxJOWwLye+LBOT5XQaF6f87tSRi/y2eSy67xtnjZZM1P5Sv2jrIDKxPS3LJ0/XSBxUp0J5KweLadVZgsY1UqPYXb6bJDIkKbDXsTrIA63kYpSBWc9za7nqZ3zW89xsNpkurxodw/RrSZRdPUpusdma28urNNexvRlxHdvQnF3HtjfiOrb2si+0WPgs7ps9weKCwa1kzxbTsRq4XpZE7wenFoMmp0zWVO6VmbbQZJJlzRVBtUM+3uj0q6qyBr2L8piUKPeSJJ162WR3W0Zw5pb4yVX76YaIvdcLsnIJ+qjGNENipcrc1PGR7pisrrPXtHk/qHaIvh9vtylHQqqf4vyYQju5gaBV/phCTSgGqezZfhZt4v48SF1o+VnWKn4eJHSFUG/bnIiEP3ijHFFXe7mSp9ohuqbGvWakwKmmpvhRsoKCgoKCgoKCIIp/AclJ1fInWnk5AAAAAElFTkSuQmCC",
    "incognito-logo": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAGi0lEQVR4nO1caahVVRTelqVF2USQ2QwRTTT+CBqNCv+kTdIczaDQQFD5pxwi1LR+NCAVmREVCUVFE/TD/GGFJkFqg1lkpA2mlqn37u87zxWrt1/dbu/ed8+5+5x97nF/sEDfu2fvb31v3X3WWXudbUxERERERERERERERETEfyEiwwDcB+AnADUAP5P8lOT8JEmuE5F9TEroNXqtjqFj6Zhu7PUA7tU5zc4EERnmxJBWBqAO4O0kSa4WkRFtxhqhn9HP6jXtxiT5rNmZAOCuIQRpFn0DyccAnC0io9T03+5nG1KOdYfZGSAihwL4M404Pg3AFhE5xFQdAN4MJXKD2K+bKgPAGaFFbhD7TFNVAHinREK/ZaoIa+1JAHaUSOgd1tpTTNUA4IXQ4g5iz5sqQUT2BbCtBMI2R/V2EdnPVAUA7gwtahuxJ5uqgOTnoQVtY5+ZqtwEGV7MtmatPd70OkjODC1kB/aQ6XWQXFMCIYeyNT1d2QNweglElA6Xj97NqUlODy0gOzQAD5peBcnloQVk57bU9CJE5OAyPXJz6IjeISJjTK8BwO2hxWNKs9beanoNWh0LLRzTR/UbptegNxcAUwHcr9GdJMkNSZJMJHkRgHMAnFav14+u1WpH1Wq1I7Tm0MZ2azWP/q7dtbVa7UidQ+fSOXVu5aBclJNycxyV6wPFqhQRERERERGRDVqYEZED6/X6sa7B5VJr7W3a+kVyhja8kHwGwEIA7wL4AMAi1wo2YF+T/FYNwFoAmxqMDakYm363duA6N8Y/Y+ocbi6dcyHJpx2XGcpN82flqpyVu/oQvMikKZNLzyaTfBTAqyQ/ArAOQF/oXJj+cuo+AD8639THueqz+p7L9peI7JkkyfUAXgHwQ2gBWBJTLVQT1UY16kpka+1NADaGdoolN9XIWntjJpFJXtZLRSGGF1u1uiSL0KtCk2fv2YrUQmsDd6DI2KJ1bHcD0rbcKbqEudqE1krGqQ383y1vUxpuzMvdGCG4b88S0V8WRG4jgJdVsHq9fpyPtEpEdtGxrLU3u5v4poLE/iI1WQCTchb4PZLjRWS4yRla4SM5AcD7Ofs0KQu5XXPaivoEwLkmEHRu5ZCDX8tVs0yk6vX6Mb7WO/Q/yd0d/Inr3xeV7gGQePLtD9WqK1LuK8cuiWwjeYEpGdwmxPZuA4jkxV4IJUlyTda/vuaXSZJMbB5TRHYnOVtfTcvha9zMYR3JWTrnIL5dmfV5QTVJkuQq4xOu6LI1A5kXW4w3K2+BB7FZg3EB8FIGv7ZmekDpBNrNoylMGkLW2hNaOLeuaKF1zhZ+nZhyrFXW2pNNnhCRkRoZnT7QtErfWHw0/20tfBre4R9K1/OZqkGuIjeRG0PyCQCb0zqmyCjUCpKPuFryV76EHoqPe+B5XJuCTCjoK8K6VhUg9MP6xNcUhXMKEHpCu1ekC0feQptA45iyIS1RpEgX9bN5j1NZoZmuQX11AeNUVujpKSJxagHjVFNoEdlDNz47EGiJfjbvcXpG6FZrZbsyqPSLNI3kN43Xu3/rz6a2E8fXOK3y6HZrehBo2tUqnxaRg0zJoflxC6E3N6aUochpMf1CkvP0XKRWXz3vRZccoEWzNuu6+jZPfW3XPpzH4/d4AAtStCGsFpEDTEmh3HR5SbHttsDtDI3MK3rndrEJ8J2WI8skuHJRTsoti09Oizleo9zVFrII3Eyuj+RYb8Sy+zPWY/vaXG/EAPzqiZRok6MJDNfk6MUf1cYbMZ89d+g/pWuUCQR3lJu3vg9dt72R08qZx4gW3aQ1gaBz+/RFG3e8kdOEXo8w8yj0LyGi2kWzt2UQwGveUz7X5/GUx0iYbQqG2zTwxf/JzH0cnR536eOOjf4xzsuN6P95n+Wjj8PtmE8rhLSeaAvAeiD9fRGHR4nI/u7Vi2752iRJrjVFguT5AH738BX8WET2znNd9tEC5s5THWdCQFsJPKV+S0RkL9/89JUHkh96EHl98INTROQwkis9iL1Ux/LI63CSyzzwWumTV1fQdZbkYg+R85u+C9JNI6Re6/qifbx7s7h0BxDqlrzruBcPtozk5Wl6p13x/gpfrcbqS6naDBqhRXJfBSi6CCf5nLX2FmvtqSIyWsuTzkbrsRDuZcz57rNe5lUfghf8h4Lmxh4dlkBWWH6fGe6V49BCSZffpEWmzKhINEvpo7oK0cyyR3XFollKG9VVimaWPaojIiIiIiIiIkwr/AX2WGikU6aAUQAAAABJRU5ErkJggg==",
    "newFile": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAExklEQVR4nO2dTY8VRRSGe2EGXWgwGiPowmjUlUE0YEycQYhx5W8wuMEVuiCCO4WtBjJuUHZsXPkJIcSF7ojRGBy/SPgLIGCiprveM8Nr6k7HzDBdfT+qu6tO3TpJream+q2nz5yqU3Xq3qLIli1btmzZsmVTYyTvJvA2RX4g8A9FGKwBhiKXCOwtUjKSj1Lkl6BwpRF4SZFXi2Q8OUbIkhjsOlyEByqJwx7F5NAgZQ5gE/g7MqD/Jgk7OFjZAnOx9eUDFUVeK7RZcLCyuY00pQg7RtBJwo4VdHKwYwadFOzYQScDWwPoJGBrAa0etibQqmFrA60WtkbQKmFrBa0OtmbQqmBrB60GdgqgrVFk/9gt1pBnkKHB8s5G7uwNtsilbulNJy48XNnkecc8x+OGDZjuyE0vLDxc2QzDwu7Ls7ulN50ozlMrMmjJoEN7IbNHS3BwOXRIeKg5RksGHdzjmD1agkPKoUPCA8wxWuJqOWGRDDq4FzJ7tISDBqxRZIUiywQOUeRlluXjJO8nuUByG8mHWFVPUuQAgbcociaHDpkQLvAdjTlI8oFCkykBXFHktPXYQqtFDvg2gbM+e9PRWHCY4mxXCSwVqViknvwZye1FShZhqDgysXa7srDHViInCHxJkSsEbhJAfSR2kyJ/1H87PlqZkNv6JeoSGw9k4erq6xNpBp63SzUCf83wnFsU+YTGPNc/3Y2iY/Hk1fGQLRwC33T43Is05tl5An2kVSN5T52YrPbynyRyyl7VThs08Gmrvqp6miK/DqBlxWaRqYK+SvJepzbgBQJ/DvjSr/dWNhZ4hbE0BvLw16ftM/uAHRD02dZwMaQnN3l212Ek0EBKV1pdT3xDxORxbaXTCTLQIE636Fn2eIE2SXmH5I5RA47WXxs0q86TekEDa65duHqdPPsSDji6pU9bMDl7f0JjdmkF/a1Ti28yQu7Y0if5sKfeCzpBG3OwJa326ruXMdrVkTG7dYEGbpN80KHjTJSgx8wpcYIW+dm5CzfLBtFQoO0uILmgCfSyQ8P+LvrvdYzAPj2ggUMODSeiBy3yvibQ+xo1AF9HDxr4Qg/osnzMoeHKNMmI14A3Pne6pOZ3PaDZXIsx0b5GQzLSlU2U1ADXNYFecAx0vEd16MkzJTVApQn0XR6ge6vtIPlIaqDv8wgdXjdqWxkA76YVOkrvydDrRu2W55I7R30mNxkCLzVqAL7qov9exwh8rge0MW84NBxXAPo9PaBFPlKcgi9qAv1Ty6bSrWhBAzd0bSoBa3mbdDjYbzqPseLd+PcvGwtQO/Fji5aLXn03LP0mSkbaQZ/3hhzsxxRM84Gn9Zy6Fm5WKMdmSkbaD2ef6Qb0+m2lmMoNTnmA+T+pmTIZcbUPOoG8oZh7ZVDQgGFVPdXyAzzD6mlulzuvMK1/wmlo2OeceuzdQFuWFQoycI1l+USnkO9Yyx6myPcDTpCvOPUAewMWOe4p5skI7Bl513CQbxB4sZhH4/oV4yHC2uXewoUW4/oEedJr6ef2Ytvnh71frdBkNGaXrYUbZWvdFMKf72ydnKLRmN0U+bi+Rzh9HLb3yoe6jZWC0X5dBLBki1ts3YU9BRkdi60nLrbZI7Lf7KZ9/ZlFn124/wBxdyCcb06LmQAAAABJRU5ErkJggg==",
    "saveFile": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACD0lEQVR4nO2cMU4cQRQFfwRIcALgDJCBD2VDiENChwuHAhEZn8EnsLAERIXGGlnWyqyY2em3f/+8ipG6XtHqzSbCGGOMMcYYY4wxxgSwB1wCD8BvPkA0YOhZK/Su0/1bgWPgx0fiblHoXLH7mzw4ckcjn/8y9O/Txe6fi1HEdoTOEbt/k6uH3nxs4ImRRBufQWcNVP4Wm2Js5A6lz4T+m4k9QvQvSp+J/fWxR4r+QenTwF8be8ahtbFZgxD6tPCXxl7HMIQ+LfylsdexC6FPC//WWyYTDaFPC//WWyYTDaFPC//WWyYTjQQ4tAiHFjGL0MBhc8HV7kdzCX3VXHC1+9e5hH7tYqtvdndef253/iQopA0OLcM3WoRDi3BoEQ4twqFFOLQIhxbh0CIcWoRDi3BoEQ4twqFFZA79DCyAM2C/uej7/vvAOXADvFQL/RM4iWQAp71bidDPGSMvxR58sxViQ1lEcoDbCqHPIjnApwqhDyI5nePWh44tgWy70glV3ZVOqOqudEJVd6UTqrornVDVXemEqu5KJ1R1VzqhqrvSCVXdlU6o6q50QlV3pROquiudUNVd6YSq7konVHVXOqGqu9IJVd21zufYCvEr9QcGC3GvCH2x6ZUJ+KwIvQs8Ml++AzvNQ//zWePHmUY+kkReutlfuveq+A/kE3DXPReym2yMMcYYY4wxxhgTuXkDb/0B3KqLFqEAAAAASUVORK5CYII=",
    "saveAll": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACY0lEQVR4nO3cPW7VQBiF4REgQApsIFAjKugCS4B10PJThpKSMvxshIYlgKgIWwAqOgRSoHrRgIVQZBvPeObcsX2eerjz+Y3joMnNDcHMzMzMzGyLgIvAI+Ad8J0JZu6X9JojYzwJSwFcBT5MifuvmXv2Sl2/mNjdnZwcOZq5b6/U9YuJ3T0usoS2Qrcdu3smryV0u7GBb2QK8/ZNes3E0Z6G1uRGjmrsW3DOtmJnXMBfNfYtPGc7sTMv4Lca+1aYs43YuwqtnLOJ2BsJvfvYzBAWMmfV2KfPLipdwH7xwftn3C8UmupnFyNr5zgsOvjwjI8ppPrZxcj6OX7G2LXu7O5OPuz2KaL62cXI+k0Jtc8uHLp86N6zC4cuH7qXQ//h0CIOLeLQIg4t4tAiDi3i0CIOLeLQIg4t4tAiSwx9AhwBB8BesQsYnnMPuAU8A37kDl1yoKQNMuf9BNwIOwLc7GZYdeiTXUY+FTv5zl5S6KPQCOD5mkMfhEYAt9cc+lJoRJxltaFDYxxaxKFFHFrEoUUcWsShRRxaxKFFHFrEoUUcWsShRRxaxKFFHFrEoUUcequhh34FNeeDURboqyL0tdIf9bNAbxWh7wysf8h23FeEfjGw/gJwzPq9B84rQn8Ezo78kf7xyiNfKRb5P6GjeyP/Lt7ZD+JzbCU/IOM1vImPi6J38sTQn4HLxTfdoglf6ddDjxBLMPHbKr7H+EzK61pe6OiVHyOa0NGX7oNUzs3Zc5PIE989/xK4C1xv6R2jzVrJf830ZxcZoX12oeCzCxGfXQj57ELIZxdmZmZmZmZhfX4BCA6DqXhR6dwAAAAASUVORK5CYII=",
    "undo": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAC1UlEQVR4nO3cz4uNURzH8S8ZimwoIqykyJ6bv4CEsBUri8kCGylTiH+ADJaSv2CSjZ9rtmOUO9lJzSS/Fn7OW6f73NwmwzzPzD3ne879vHazO/c9T+c59zznuWYiIiIiIiLyB3Cx50/pV2QA1Y0QOVDoCJEDhY4QOVDoCJEDhY4QOVDoCJEDhY4QOVDoCJEDhY4QOVDoCJEDhY4QuY++Ae+BNvAYuAWcAnYCS7L+5zqK/D/vgNvAnuyiZxR5tgngBDBk3mUcudcb4Ih5VUjkXg+ALeZJgZG7PgBHzYuCQwczwIh5UXjs4Dqw1DwAzlG2UfNiAK7sC+ZF4Vf2DHDQvCj8yp4GNpsXHjaVgCFgHbALOF3td/xYhNj3zROP26TAGuAS8HmBsQ+bJ143/oH1wJ0FhJ4Elpkn87lBWrqxnQS+N4x93Lzx/HAW2N9w7n7pcov1X1e2pR9buFk20TKPPB+gAe42CH3TvOIvV7Y5UC0FPzV4UuNv+pgrtjkBXG5wVe8wz3B4bBdY2+DGOGzeUV3Z5gjwpGboG5YDnL1aAZypGfpR6jFnCWjVDD2ZesxZovP1vI6p1GPOErCiZuivqcecJRQ6Dk0dkehmGAlwtuYcreVdE8CzIr+weFLsV3BvgKvUtz31uLMCbAC+1Iz81vU2qUfAvayPihW60ujanXrs2QAOAD+pbzz12LNB57hB09NLx1KP3z1gY8M5uavt7gCNw3XylQari9kOpf4sbgDLqw2iVnWze9pwLp5tzEoFrKpivQA+ks4UsMlKBGyrjl95OIi+10oErAZe4cN5KxUwgg9l79DRWUalds3N6299fHb3K/GcXO504SR0eClonw0K4HWCyGPFLuHmEl6ijBi47eo9wgTLu4k+Bx4PG0QDv3cBbK1iLKbwZGTU7asRqQArq/dMnle/pTHfH6+arub5h1XYYfcHx0VERERERERERESseL8BBy3/MpQdp94AAAAASUVORK5CYII=",
    "redo": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAC2ElEQVR4nO3bTW/NQRTH8SFKQiwQDxssWAnrK3gFggWJrbAUlJWFJvey6o5EPHXT8B6EBbUXO9E2qWCHBJHopi6+MjE3uWkl7cxtZ86Z//m8gnN/d3L+8+icMcYYY4wxxhgZgNHSNTQC/1jYmYK2sDMGbWFnDNrCzhi0hZ0xaAs7Y9AWdsagLeyMQVvYGYO2sDMGXU/YwCrgAHARuA9MAG+Bb8AcMnSc4nCPAGPAZ3TQEzYwBJwFptFJftjAaeAD+skMG9gNPKUussIGTgBfqdOok8D/68Af6tUpHfBq4A516xQNOQR9i7q1pbSLmnUkhHys8p7cljKF80vmWnWcBMs0T+4Cz4FhoAVs8yvJFapXZch+xTeIH6G3b8pYs7qQhwZcVo/7kVugbj0he8C5xIB/AVcL1i3/wzdvq3M6sRcfLVy7jpHshf3kFBcE1C5/JPeETftY404AFSO5r218SphdbHcCqBjJXjjji9V2QkitawHfZyND/plznrwY0e2iXzitjvHMCSJ+JPcALyKDHnaCiB/JPcD7yKBbpWtWCfgSGfTW0jWrlHCDaG3pmlWyoDOx1pEJ8C6ydbRy1VaVcOMzxuXSNauUsGCZKF2zSglL8C6wuXTd6gD7iXe9dN3qhG3Sj5FBzwI7SteuDvAgYVQ/LF23OsBh0lwqXbvG9jGVEHTXXx8rXb8q4T2KuusG6oQLNLFbpv0e2Qdy6WGfYjCzwA1gy8oOiwoATxhcN5zcXAEO+hNz215dGPSuwo+CvgOvwp+0wdUMOC7kIvobYK+rGTCCDFPARlcz4CYyjLiahedvt0unDMy4JghtpGTP/g2sc00QXmrFXk1YLs0J2gN2Ao/JrxmtYz7gZMKh7iCuuaYC1gBngMkVDnmy+undUgGHgHsJJzWLeQ3sKf37RAL2AeeBu+FR50z4iM5FLMFfhseg60v/HmOMMcYYY4wxxhhjjDHuf/4CUwgDGss7Nn8AAAAASUVORK5CYII=",
    "folder-icon": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACXklEQVR4nO3cv04UURTH8aFCrEQSYmGhBJ5ALXgC18Q30DcwiIWWoNFnUB6BBDp6bUz804lWSiXEB4AlYtyYr5nkFhsh4xnmzrk7c3+fF7hnvplsZg/sFIWIiIiIiIiISKaAC8Aq8BE45vz+APvAJrCc+romCnAV2G0Qtyr689TXN0l3chuRxz0ochc+Ltp2AiwUOQufyR52ipwBQ/zcLXLlGHnSlU9aH4CHwLRC+/hUPonpjvaLHe/Odhq6q1YU2sd7hfYxVGgnCu1EoZ0otBOFdqLQThTaiUI7UWgn0bd4IiIiIvEAM8AzYA8YeT0i9cAoNFsv/+HIEvld6ol74G3Zsir009QT9shaVejy1pc4vlaF/hXpEIGfuqN9fKsKveE0RA5eVYW+k3q6HhlUhZ4GjlJP2ANDy7P0duope2CrMnIIfT/1lD1wzxL6sr56N/4qPvff0CH2m2ZnZe21KXII/Sj1tB22Wif0tdTTdth1c+gQ+3PqiTtot1bkEPpF6qk7qP4vgIFbqafuoJvnCT0FHKSevEN+lM1qhw6xtWSKsUQyhB7UOCh3t5uE1pLJvkRq9ntDLZkiLZEMobVkirFEMoS+BPw2HJbzEmm2cegQW0umGEskQ2gtmWIskQyhtWSKtUQyxNaSKcYSyRBaS6bT4r9GrlyYnHFQ7m60EVpLplhLJENsLZliLJEMobVkirFEMi6ZDscOy9VhK69j+ye2Pj7gZauRQ+grmf/lZR+Ybz10iL0UDszNd2DRJfJY7IvAE+BLeFNuX52Ea3xcXrNrZBERERERERGRYjL9BcEs+3kWPNUUAAAAAElFTkSuQmCC",
    "folder-arrow": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAABVklEQVR4nO3aPU7DQBBA4SUFUHBwqIhEH+5AEXEiOABCKR8y8jaAkA3Z8f68r4wsZebFdiwlKUmSJEmSJEmSJEmSJEmSFAu4Au6AV+AFuJ1e83M4b+RL4InvnoFrY5eNnBk7IHJm7IDImbEDIhs7MHLmmb3wEe7I744Lj/HR7x9n8ufZuubYH99sVPwhnLEDImfGXogz3AKMHRA5M3ZgGPyCjAti7MAQw8cm8NIeNjYbLD5c7C0XZpTYNSxKBTMUVdOCVDRL94tR4UzdLkTFs3W3CA3M2M0CNDRr84PT2szNDdzi7M0M2vIO1Q/Ywy7VDtbTTiv+EtDcz/3UtBvwUMUg28belx5iB7z3GnlF7DfgIhUOfeo58sLYU4NdKgl47D3ygtiHVBpwM8c+zZfQfY+Rv8Tez7tOOx+mBilK0XtUhaZ9R9tZkiRJkiRJkiRJkiRJUmrMB8iTOG5Bg5VCAAAAAElFTkSuQmCC",
    "execute": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACLUlEQVR4nO3dMYoUQRTG8RZRERQ2EQ011sQLeItNDb2CeIMVFTHcK3iF3guMuRNPMGuwywTiJj3g/E16QBBl131Vr96r73eCqo+G7q/7FT0MIiIiIiIiGQG3gbfAN+Ac+Ag88F5XOsARf/oOvAHueq8vjflK/ps18Aq46b3O8LicJXDovdYegt4bgefeaw6Jq9sBn4En3mvPHvTeBHwCDrz3EALXtwFeA3e895I96L0V8BK44b2nJmFvAbzw3lcPQf/+hPLMe3/NoKwtcAw8HHpHHRdz1b8/9Iq61t1Wenwsu6v0+DrpptLjb9dFpacdU+pKT3s2KSs97VqlqvS0b5Gi0hPHGLrSE8t2rvSPhmiI6SJcpSe2dZhKTw7L5is9uZw0W+nJZ9dkpSevqalKT36bJio9/Vi5Vnr688Wl0tOvsWqlp2/befD+loKu472CruNcQdehoCt5pyu6/M3wg26GZenxrjAVlsJUwQvTS6XC9Jq0ML34r0CfsgrTx9nCNG5QmAZoCot7yos4Rg05lqWx3cI0iN5FZbZGO6amJouseadLq5XZmnPIY7PTn9acAl42P89srXLA6zAT+tYqBfxjPnNyb+hV4YC3YSuztcI3uqfe+2tGgYAXKU66WjMMeJXq7LY1g4A3KSuztWsEPKWuzNb+I+Cfc2V+7L32UK4Y8thNZbZ2yYC/dleZrQGn/wi438psTT9TqPt7kKP5yj7T70FERERERESGeH4Ba6DZnW6HaMEAAAAASUVORK5CYII=",
    "clear": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAC4klEQVR4nO3dQW7TQBTG8VmQFrIBLgZh1XIStpXgAqwQJRJnANGmHIJCWSFRwYr2FC9/ZDtVSRsSJ43nvXl+n2SpUltp5qdPiT0ZxylFIpFIJBKJRCKRSCRPgAHwDJExIt8QuUDkcvbzuP4dDDINx2eAfUTOmU5ZelR/A/va4y0uwD1EXq8Evg1+COxoj7+IALuIHK2NfI09Ae5rz8N0gB1EPm6MfI39GXigPR/fyNPAzocc2BmRAzsjcmCnfMh9xiY3ch+x0ULuEzbayH3AxgqyZ2ysIXvExiqyJ2zuukCUD3tS7Kof1pt8G/t9Ki2U0uSbBzxPpYTSmjzf6t9FvIRQapPnWz1KlkPJTZ5v9TgZR/6gjrQd6NNkMXhCbqAvk7XgDbmBvkiWgkfkBvpLshK8IjfQh8lCXJzCTZcc8FTb2HeTp3Wbf6lfsMya/GnFQI8ReVlwm/fsN1nk5GorFvCiwDa/KaPJzO93Q+SgIGTdZdJ1m3wzRTR7yfiLQC4C2wuyaWxvyCaxvSKbwvaObAK7L8iq2H1DVjnPNoA8aHEx0tnNN+TAtnDzUHXZ2WIXT6eDpEts7SbXE4Q9K02gC2wTTW5umPyh2eROsS00uZ4UPLHYBLaBbaHJV6lv5V08yO/AUHlsBy6Qq1QfQFrepcMm2NaQqyDy5z/Qj5KRsA62ReQV0I+ToSDyqljkEl46Wn/abhl5xZvhmfaboRvkKtXehSUTOKomqji2XRfI/6xxnFs74afN1l8rFyNbvATP2mw8NXmDRaUs7cFjkxdMcKLZbDw32Uqb8N5kCxOmb8gaE6evyDkB6DtyDggCuXsQArl7GAK5eyACuV0qxHqj+eqN6MMF/zvsxcVIZuyzelUQHs6OUf0ZZCCrf0nrSTS5a2wJ5LaLQMd3QI7X5AxfDf9W/YZJ5w87+Kl+s6STx3eMEHmHyNfZ4zuq43T2cIPqTCQe3xGJRCKRSCQSiUQiKVP+AmTgs+tI8fSDAAAAAElFTkSuQmCC",
    "console": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACQklEQVR4nO3awU4TURTG8dGFlAVvwDPiY5CyMYoLXOkzmCA8AuzgIawkLkxsUTff+cyUWVSgpdg7554z/f7JXXaY+eX2TGmnaZRSSimllFJKKaW2NJIjkq8JXBKY0YxbtYAZgQuSByR3+kLeJ3Bd/WItyGotyP3SyCMh22PYV0V39nxc1N5BFnSRB+Wg25lc+4Is6AIuSkJPq1+QBV3AtBx07Yux4It8IWgTNKvvRO1oq4+n0WH1YTWjTdCsveu0o60+lEaH1UeMMKObLYuACdohQTslaKcE7ZSgnRK0U4J2StBOCdopQTslaKdCQ5PcJfChe5zqO4Gj3h6n2mroFtnuvRb4khE7LHR7AkufCUE+7LDQ3cn9XPo9bjLs6NBvVn5pngg7NjS5M8ccAHZo6PnryVcEPj+Bfd4+HtwELjz0ULBTQA8BOw109pmdCvoZ2IdNsNJBrzVGgJsmWEOF/toEKx00NTr6h+Z6yGe6GerjHUOPDib/DJ1iRnMAyOGhu5l8usZMHq3xS817Aj9WHus5qz1We0xyNz808G5T5O44J8WAH57DSWpoki8J3G6MfHecXz1C37Z/Izv0702QF44j6JVIwMdNkBeOo9HxxG7cI/CJwJ/ukYO3//PPSHczPO7hZng8iJvhP29/FjqhSqWAHkKCdkrQTgnaKUE7JWinBO2UoIcOrWWCpudG0I62ZNDARGPCln0x9a0Icgc9FrQtgx6Xg777cXWsnW2LwJO5ScCHMZVSSimllFJKKaWanvsLcUUQHAHImrwAAAAASUVORK5CYII=",
    "attach": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAADZ0lEQVR4nO2cO4wNURjHP494S4SEREUiIhoRUYmIQiUKKqGg0KMiGo2g8IrnolDSErtREaUSQRCJ1wqJZ7yC/e9PZu8mi7XMvXfOzLlnvl9yq5ubO+c3//nOzJlvxsxxHMdxHMdxHMepDmA80iGkt0i9SHuBcRVuUpognaS/n98+Une2A6retmQAViH1DxPdkH0FmFD1NnY8wDSkZ3+V7LKLA+n8PyW77PYB1uaS7LJbB5iJ9Kop0V6zmwfpctOSXXZzAFtaluyy8wHMQfrQtmgvIyMDjEa6Vohklz0ywPZCJbvs4QALkL4EEe1lpAEwFulGMMkuuwF9fbuDS667bGAx0vfSRNdRNo015lulSq6jbKQDlUiuk2xgOZIqFd2Q3ZPszQNgCtKjyiUPyd5nKYK0p3K5v4vutRQBZiHdiUj0a0sVYpItHbSUIQbZUlc0bQvAJGAd0hGk60gvkD4Pbug7pPtIl4BdwNKOkJ2NAVZbRAs9Z5E+NjmIh8C27OwiStnSBWBGeIP/H/j0gUOq3fNc6SWwGRgVhWzpDbDeYgBYgfS84AFeypOgoLIbXU2zLQaAjcEWeKRHwLycd79vF/i/n4GteY6q0kA6FfjQ7QXml5bsbOKGuRYb2V5HOh5Y9ktgYdBkS1+BHcAYi5WOly3dBBZZJzAo+0RHyZZ+IO2P5uIjSdnS3WYvlKIietlSP9JpYLJ1OtHKlh4DKy0lBmWfjujUbx8w1VKEiJKdPJSX7PguMhKV/SCK1bWalJHuqNYnKpZ9Jqhs2FT1OOshWwOTY66bB3WRfTZgqrdVPcaY+ud6Qk6MVncILXko1UusrgDjBm5RhZbcEL3T6ghlJXmofFy0ukEeydn3RU6Q0j2rE+QpF4M9x4Ve1EjvrS6QN8m/9BoXdp4t9VkdaCbJNvy37Sdb+mSp00qSC1+Ikp5ayrST5EKTLV21VClSctuypQOWIkWUi0LLCKyx1AiR5LaSnb1SAiZaSoRMcsvJlrosJcqUnFt21n2UowO1YyijXLTU6ycdtVSoIskjyO764z+fZC8XtBSIQfJfZUvfgGWWAjFJ/kP2KWCDpUCMkpME6ZhLLueVZ42HMT3JwUV/dcklgHTOa3J5LyY5N5Ds7PFj6bBPfAHxJkLHcRzHcRzHcRzHcSw+fgIhCpbOR6lhggAAAABJRU5ErkJggg==",
    "newTab": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAB1klEQVR4nO3byUoDQRRA0ezirP/g9HkOIILDQvDrVNw4G8FPMIIuw5U2DQ5E7YaOlXp9D2STTV5f3qIDVZ2OJEmSpPCAaWAq9RwhAUvAMfDIhwfgCFhMPV8IwPq3wN8VwddSz5k1YA7o8bc7YDb1vNkCdqluJ/W82QLOa4Q+Sz1vtoDXGqFfUs+bLWpKPW+2MLShQ8GNNnQouNGGDgU32tCh4EYbOhTcaEOHghtt6FBwow0dCm60oUPBjTZ0KLjRhg6Ftm50cb4N2C5OBQHPtE+/fPatsZ31K05sAtepn3SCXAEr4zjVaeTRp1ibO58NHI74EQ0dNBm6OOyt0XpNRe4Cgx9+RLy36Ro6l9DlVle53tBWvUYil6EPUj/NBNtr+vWueG/UV7fAQmOhy9grxv7iAlhuNPKn2DPAJnBa/h1tmz5wAmwULTpRUFPqebOFoQ0dCm60oUPBjTZ0KLjRhg4FN9rQoeBGGzoU3GhDh4IbbehQcKMNHQputKFDwY02dCi40f8Wul+j9dM/jRUPw4s5VZ2knjdbDG+AVbWRet7cr9tdVYh8GeosXArAKnDzS+TrsZ3qbBtgHtgvbx4Mys99+d186vlCYnh5qZk7I5IkSZI6k+wNJgs9CuOiKBgAAAAASUVORK5CYII="
}

function loadIcons() {
    document.querySelectorAll('img').forEach(img => {
        if (img.id && imgIds[img.id] && img.src !== imgIds[img.id]) {
            img.src = imgIds[img.id];
        }
    });

}

loadIcons()


const versionLabel = document.querySelector('#version_app')
const editorContainer = document.querySelector('.editor-container');
const tabsContainer = document.querySelector('.tabs-container');
const newTabButton = document.getElementById('newTab');
const attachButton = document.getElementById('attach');
const executeButton = document.getElementById('execute');
const dragRegion = document.querySelector('.drag')
const statusText = document.getElementById('statusText');
const statusHolder = statusText ? statusText.closest('.holder') : null;
const attachLabel = attachButton ? attachButton.querySelector('span > span') : null;
let connectionState = '';
let injecting = false;

function setStatus(kind) {
    connectionState = kind;
    const label = kind === 'on' ? 'Attached' : kind === 'waiting' ? 'Waiting for game' : kind === 'busy' ? 'Connecting' : 'Disconnected';
    if (statusText) statusText.textContent = label;
    if (statusHolder) statusHolder.dataset.state = kind || 'disconnected';
    if (attachLabel) attachLabel.textContent = kind === 'on' ? 'Attached' : kind === 'waiting' ? 'Waiting' : kind === 'busy' ? 'Connecting' : 'Attach';
    if (attachButton) {
        attachButton.dataset.state = kind || 'disconnected';
        attachButton.title = label + (kind ? '' : ' — click to attach');
        attachButton.setAttribute('aria-label', 'Attach: ' + label);
        attachButton.setAttribute('aria-busy', String(kind === 'busy'));
    }
}

function refreshStatus() {
    if (statusRequestPending) return Promise.resolve();
    statusRequestPending = true;
    return pywebview.api.GetStatus().then(response => {
        const result = JSON.parse(response);
        injectionState = result.attached;
        if (result.attached) {
            if (result.state === 'menu' || result.state === 'loading' || result.state === 'teleporting') {
                setStatus('waiting');
            } else {
                setStatus('on');
            }
        } else {
            setStatus('');
        }
    }).catch(error => {
        console.error('Error fetching status:', error);
    }).finally(() => {
        statusRequestPending = false;
    });
}

setInterval(() => {
    if (!injecting && !document.hidden) refreshStatus();
}, 3000);
const minimize = document.querySelector('#minimize')
const maximizeButton = document.querySelector('#maximize');
const closeButton = document.querySelector('#close');
const folderHeaders = document.querySelectorAll('.folder-header');
const leftContainer = document.querySelector('.left-container');
const resizeHandle = document.querySelector('.left-container-handle');
const topIsland = document.querySelectorAll('.top-navigation > .icon-container')

const settingsType2Buttons = document.querySelectorAll('.settings-option-button-2');
const fontSizeSlider = document.getElementById('fontSizeSlider');
const resetEditorSettingsButton = document.getElementById('resetEditorSettings');
const editorSettingDefaults = { luaSuggestions: true, minimap: true, smoothCursor: true, smoothScroll: true, fontSize: 14 };
let editorSuggestionsEnabled = editorSettingDefaults.luaSuggestions;

function setToggleVisual(button, enabled) {
    button.setAttribute('data-enabled', String(enabled));
    button.setAttribute('aria-pressed', String(enabled));
    button.classList.toggle('on', enabled);
}

function setRangeProgress(input) {
    if (!input) return;
    const min = Number(input.min || 0);
    const max = Number(input.max || 100);
    const value = Number(input.value || 0);
    const ratio = max > min ? (value - min) / (max - min) : 0;
    const clamped = Math.min(1, Math.max(0, ratio));
    input.style.setProperty('--range-progress', (clamped * 100).toFixed(2) + '%');
}

document.querySelectorAll('.settings-page input[type="range"]').forEach(setRangeProgress);

const mainBackground = document.querySelector('.main-background');
const settingsBackground = document.querySelector('.settings-background');
const hubBackground = document.querySelector('.hub-background');
let activeNavigationView = 0;
const autocompleteData = Object.create(null);
const autocompleteMeta = Object.create(null);
const autocompleteEnums = Object.create(null);
const autocompleteGlobals = new Map();
const autocompleteSet = new Map();
const autocompleteServices = new Map();
const autocompleteClassDocs = Object.create(null);
const luaKeywords = 'and break continue do else elseif end for function if in local not or repeat return then until while'.split(' ');
const luaConstants = 'true false nil'.split(' ');
const completionSnippets = [
    { label: 'function', kind: 'snippet', detail: 'Function declaration', insertText: 'function ${1:name}()\n\t$0\nend' },
    { label: 'local function', kind: 'snippet', detail: 'Local function', insertText: 'local function ${1:name}()\n\t$0\nend' },
    { label: 'if', kind: 'keyword', detail: 'If statement', insertText: 'if ${1:condition} then\n\t$0\nend' },
    { label: 'if else', kind: 'keyword', detail: 'If/else statement', insertText: 'if ${1:condition} then\n\t$0\nelse\n\t\nend' },
    { label: 'for', kind: 'keyword', detail: 'Numeric for loop', insertText: 'for ${1:var} = ${2:start}, ${3:end}, ${4:step} do\n\t$0\nend' },
    { label: 'for in', kind: 'keyword', detail: 'Generic for loop', insertText: 'for ${1:key}, ${2:value} in pairs(${3:table}) do\n\t$0\nend' },
    { label: 'while', kind: 'keyword', detail: 'While loop', insertText: 'while ${1:condition} do\n\t$0\nend' },
    { label: 'repeat', kind: 'keyword', detail: 'Repeat loop', insertText: 'repeat\n\t$0\nuntil ${1:condition}' },
    { label: 'do', kind: 'keyword', detail: 'Do block', insertText: 'do\n\t$0\nend' },
    { label: 'local', kind: 'keyword', detail: 'Local variable', insertText: 'local ${1:name} = ${0:value}' },
    { label: 'return', kind: 'keyword', detail: 'Return statement', insertText: 'return ${0}' }
];
const snippetLabels = new Set(completionSnippets.map(snippet => snippet.label));
const builtinGlobalFunctions = 'print warn error assert require type typeof tostring tonumber pairs ipairs next pcall xpcall select unpack rawget rawset rawequal rawlen getmetatable setmetatable getfenv setfenv loadstring newproxy collectgarbage wait delay spawn tick time elapsedTime settings UserSettings gcinfo printidentity version stats'.split(' ');
const builtinGlobalNames = 'game workspace script plugin shared _G _VERSION Enum Instance Vector2 Vector3 Vector2int16 Vector3int16 CFrame Color3 BrickColor UDim UDim2 Ray Random TweenInfo NumberRange NumberSequence NumberSequenceKeypoint ColorSequence ColorSequenceKeypoint Rect Region3 Region3int16 Axes Faces PhysicalProperties RaycastParams OverlapParams PathWaypoint DateTime Font SharedTable DockWidgetPluginGuiInfo FloatCurveKey CatalogSearchParams task math string table coroutine os debug utf8 bit32'.split(' ');
const builtinVariableNames = new Set('game workspace script plugin shared _G _VERSION'.split(' '));
const builtinModuleNames = new Set('task math string table coroutine os debug utf8 bit32'.split(' '));
const builtinPreferredServices = 'Players Workspace Lighting ReplicatedStorage ReplicatedFirst ServerScriptService ServerStorage StarterGui StarterPack StarterPlayer Teams Debris SoundService TweenService RunService UserInputService ContextActionService GuiService HttpService DataStoreService MemoryStoreService MessagingService MarketplaceService TeleportService CollectionService PhysicsService PathfindingService LocalizationService TextChatService TextService Chat ProximityPromptService PolicyService BadgeService GamePassService InsertService AssetService AvatarEditorService GroupService SocialService UserService HapticService VRService VoiceChatService VirtualUser ContentProvider KeyframeSequenceProvider Selection Stats CoreGui CaptureService ChangeHistoryService StudioService ScriptEditorService MaterialService LogService ExperienceService MatchmakingService WebSocketService'.split(' ');
const builtinServiceNames = new Set([
    ...builtinPreferredServices,
    ...'AccountService AnimationClipProvider AvatarCreationService CacheableContentProvider ContentProvider CoreGui CorePackages Debris Geometry KeyframeSequenceProvider Lighting Players ReplicatedFirst ReplicatedStorage ScriptContext Selection ServerStorage StarterGui StarterPack StarterPlayer Stats Teams UserGameSettings VirtualUser Workspace'.split(' ')
]);
const preferredServiceOrder = new Map(builtinPreferredServices.map((name, index) => [name, index]));
const dataModelServiceMembers = 'Players Workspace Lighting Teams Debris ReplicatedStorage ReplicatedFirst ServerScriptService ServerStorage StarterGui StarterPack StarterPlayer SoundService Chat TextChatService LocalizationService PathfindingService CollectionService PhysicsService TweenService RunService UserInputService ContextActionService GuiService HttpService DataStoreService MarketplaceService TeleportService MessagingService MemoryStoreService TextService ProximityPromptService'.split(' ');
const characterChildTypes = {
    Humanoid: 'Humanoid',
    HumanoidRootPart: 'BasePart',
    Head: 'BasePart',
    Torso: 'BasePart',
    UpperTorso: 'BasePart',
    LowerTorso: 'BasePart',
    LeftUpperArm: 'BasePart',
    LeftLowerArm: 'BasePart',
    LeftHand: 'BasePart',
    RightUpperArm: 'BasePart',
    RightLowerArm: 'BasePart',
    RightHand: 'BasePart',
    LeftUpperLeg: 'BasePart',
    LeftLowerLeg: 'BasePart',
    LeftFoot: 'BasePart',
    RightUpperLeg: 'BasePart',
    RightLowerLeg: 'BasePart',
    RightFoot: 'BasePart',
    LeftArm: 'BasePart',
    RightArm: 'BasePart',
    LeftLeg: 'BasePart',
    RightLeg: 'BasePart',
    Animate: 'LocalScript',
    Shirt: 'Shirt',
    Pants: 'Pants',
    ShirtGraphic: 'ShirtGraphic',
    BodyColors: 'BodyColors'
};
const builtinLibraries = {
    math: 'abs acos asin atan atan2 ceil clamp cos cosh deg exp floor fmod frexp huge ldexp log log10 max min modf noise pi pow rad random randomseed round sign sin sinh sqrt tan tanh tointeger type ult'.split(' '),
    string: 'byte char find format gmatch gsub len lower match pack packsize rep reverse split sub unpack upper'.split(' '),
    table: 'clear clone concat create find foreach foreachi freeze getn insert isfrozen maxn move pack remove sort unpack'.split(' '),
    task: 'cancel defer delay desynchronize spawn synchronize wait'.split(' '),
    coroutine: 'close create isyieldable resume running status wrap yield'.split(' '),
    os: 'clock date difftime execute exit getenv remove rename setlocale time tmpname'.split(' '),
    debug: 'getconstants getfenv getinfo getlocal getmetatable getproto getprotos getregistry getstack getupvalue gethook info profilebegin profileend setconstant setfenv sethook setlocal setmetatable setstack setupvalue traceback'.split(' '),
    utf8: 'char charpattern codepoint codes graphemes len nfcnormalize nfdnormalize offset'.split(' '),
    bit32: 'arshift band bnot bor btest bxor extract lrotate lshift replace rrotate rshift'.split(' ')
};
const builtinTypes = {
    DataModel: {
        methods: 'BindToClose FindFirstChild FindFirstChildOfClass FindFirstChildWhichIsA GetAttribute GetAttributes GetChildren GetDescendants GetService IsA IsDescendantOf SetAttribute WaitForChild Destroy Clone'.split(' '),
        props: 'Name ClassName Parent PlaceId GameId JobId CreatorId Workspace Players Lighting ReplicatedStorage ReplicatedFirst ServerScriptService ServerStorage StarterGui StarterPack StarterPlayer SoundService TweenService RunService UserInputService HttpService DataStoreService MarketplaceService TeleportService Chat TextChatService Debris CollectionService PhysicsService PathfindingService LocalizationService VirtualUser'.split(' ')
    },
    Workspace: {
        methods: 'FindFirstChild FindFirstChildOfClass GetChildren GetDescendants WaitForChild Raycast GetPartBoundsInBox GetPartBoundsInRadius GetPartsInPart Destroy Clone IsA'.split(' '),
        props: 'CurrentCamera Gravity FallenPartsDestroyHeight FilteringEnabled StreamingEnabled Terrain Name Parent ClassName'.split(' ')
    },
    Script: {
        methods: 'FindFirstChild FindFirstChildOfClass GetChildren GetDescendants WaitForChild Destroy Clone IsA'.split(' '),
        props: 'Source Enabled Disabled Name Parent ClassName'.split(' ')
    },
    Plugin: {
        methods: 'GetMouse SetSetting GetSetting CreateToolbar CreateDockWidgetGui'.split(' '),
        props: []
    },
    Instance: {
        methods: 'new fromExisting FindFirstChild FindFirstChildOfClass FindFirstChildWhichIsA GetAttribute GetAttributes GetChildren GetDescendants IsA IsDescendantOf WaitForChild Destroy Clone'.split(' '),
        props: 'Name ClassName Parent Archivable'.split(' ')
    },
    Vector3: {
        methods: 'new FromNormalId FromAxis Dot Cross Lerp'.split(' '),
        props: 'X Y Z Magnitude Unit Zero One'.split(' ')
    },
    Vector2: {
        methods: 'new Dot Cross Lerp'.split(' '),
        props: 'X Y Magnitude Unit Zero One'.split(' ')
    },
    CFrame: {
        methods: 'new fromEulerAnglesXYZ fromEulerAnglesYXZ Angles lookAt fromAxisAngle fromMatrix Lerp ToWorldSpace ToObjectSpace Inverse'.split(' '),
        props: 'Position Rotation X Y Z LookVector RightVector UpVector'.split(' ')
    },
    Color3: {
        methods: 'new fromRGB fromHSV fromHex toHSV ToHSV'.split(' '),
        props: 'R G B'.split(' ')
    },
    UDim: {
        methods: 'new'.split(' '),
        props: 'Scale Offset'.split(' ')
    },
    UDim2: {
        methods: 'new fromScale fromOffset'.split(' '),
        props: 'X Y Width Height'.split(' ')
    },
    Ray: { methods: 'new'.split(' '), props: 'Origin Direction'.split(' ') },
    Random: { methods: 'new NextNumber NextInteger NextUnitVector Shuffle Clone'.split(' '), props: [] },
    TweenInfo: { methods: 'new'.split(' '), props: 'Time EasingStyle EasingDirection RepeatCount Reverses DelayTime'.split(' ') },
    BrickColor: { methods: 'new random White Gray Black Red Blue Green Yellow'.split(' '), props: 'Name Number Color'.split(' ') }
};
const globalTypeAliases = { game: 'DataModel', workspace: 'Workspace', script: 'Script', plugin: 'Plugin' };
const builtinClassParents = {
    PVInstance: 'Instance',
    BasePart: 'PVInstance',
    Part: 'BasePart',
    FormFactorPart: 'BasePart',
    MeshPart: 'BasePart',
    WedgePart: 'BasePart',
    CornerWedgePart: 'BasePart',
    TrussPart: 'BasePart',
    VehicleSeat: 'BasePart',
    Seat: 'Part',
    SpawnLocation: 'Part',
    UnionOperation: 'Part',
    Model: 'PVInstance',
    Workspace: 'Model',
    WorldModel: 'Model',
    GuiBase2d: 'Instance',
    LayerCollector: 'GuiBase2d',
    ScreenGui: 'LayerCollector',
    BillboardGui: 'LayerCollector',
    SurfaceGui: 'LayerCollector',
    GuiObject: 'GuiBase2d',
    Frame: 'GuiObject',
    TextLabel: 'GuiObject',
    TextButton: 'GuiObject',
    ImageLabel: 'GuiObject',
    ImageButton: 'GuiObject',
    TextBox: 'GuiObject',
    ScrollingFrame: 'GuiObject',
    CanvasGroup: 'GuiObject',
    ViewportFrame: 'GuiObject',
    ValueBase: 'Instance',
    IntValue: 'ValueBase',
    StringValue: 'ValueBase',
    BoolValue: 'ValueBase',
    NumberValue: 'ValueBase',
    ObjectValue: 'ValueBase',
    CFrameValue: 'ValueBase',
    Vector3Value: 'ValueBase',
    BrickColorValue: 'ValueBase',
    Color3Value: 'ValueBase',
    LuaSourceContainer: 'Instance',
    BaseScript: 'LuaSourceContainer',
    Script: 'BaseScript',
    LocalScript: 'BaseScript',
    ModuleScript: 'LuaSourceContainer',
    UIComponent: 'Instance',
    UICorner: 'UIComponent',
    UIStroke: 'UIComponent',
    UIGradient: 'UIComponent',
    UIPadding: 'UIComponent',
    UIListLayout: 'UIComponent',
    UIGridLayout: 'UIComponent',
    UIScale: 'UIComponent',
    UIAspectRatioConstraint: 'UIComponent'
};

const apiMemberTypes = {"parents":{"Instance":"Object","Accoutrement":"Instance","Accessory":"Accoutrement","Hat":"Accoutrement","AdPortal":"Instance","AdService":"Instance","AdvancedDragger":"Instance","AnalyticsService":"Instance","Animation":"Instance","AnimationClip":"Instance","CurveAnimation":"AnimationClip","KeyframeSequence":"AnimationClip","AnimationClipProvider":"Instance","AnimationController":"Instance","AnimationFromVideoCreatorService":"Instance","AnimationFromVideoCreatorStudioService":"Instance","AnimationRigData":"Instance","AnimationStreamTrack":"Instance","AnimationTrack":"Instance","Animator":"Instance","AppUpdateService":"Instance","AssetCounterService":"Instance","AssetDeliveryProxy":"Instance","AssetImportService":"Instance","AssetManagerService":"Instance","AssetPatchSettings":"Instance","AssetService":"Instance","Atmosphere":"Instance","Attachment":"Instance","Bone":"Attachment","AudioAnalyzer":"Instance","AudioChorus":"Instance","AudioCompressor":"Instance","AudioDeviceInput":"Instance","AudioDeviceOutput":"Instance","AudioDistortion":"Instance","AudioEcho":"Instance","AudioEmitter":"Instance","AudioEqualizer":"Instance","AudioFader":"Instance","AudioFlanger":"Instance","AudioListener":"Instance","AudioPitchShifter":"Instance","AudioPlayer":"Instance","AudioReverb":"Instance","AudioSearchParams":"Instance","AvatarChatService":"Instance","AvatarEditorService":"Instance","AvatarImportService":"Instance","Backpack":"Instance","BadgeService":"Instance","BaseImportData":"Instance","AnimationImportData":"BaseImportData","FacsImportData":"BaseImportData","GroupImportData":"BaseImportData","JointImportData":"BaseImportData","MaterialImportData":"BaseImportData","MeshImportData":"BaseImportData","RootImportData":"BaseImportData","BasePlayerGui":"Instance","CoreGui":"BasePlayerGui","PlayerGui":"BasePlayerGui","StarterGui":"BasePlayerGui","RemoteEvent":"BaseRemoteEvent","BaseWrap":"Instance","WrapLayer":"BaseWrap","WrapTarget":"BaseWrap","Beam":"Instance","BindableEvent":"Instance","BindableFunction":"Instance","BodyMover":"Instance","BodyAngularVelocity":"BodyMover","BodyForce":"BodyMover","BodyGyro":"BodyMover","BodyPosition":"BodyMover","BodyThrust":"BodyMover","BodyVelocity":"BodyMover","RocketPropulsion":"BodyMover","Breakpoint":"Instance","BrowserService":"Instance","CacheableContentProvider":"Instance","HSRDataContentProvider":"CacheableContentProvider","MeshContentProvider":"CacheableContentProvider","SolidModelContentProvider":"CacheableContentProvider","CalloutService":"Instance","CaptureService":"Instance","ChangeHistoryService":"Instance","CharacterAppearance":"Instance","BodyColors":"CharacterAppearance","CharacterMesh":"CharacterAppearance","Clothing":"CharacterAppearance","Pants":"Clothing","Shirt":"Clothing","ShirtGraphic":"CharacterAppearance","Skin":"CharacterAppearance","Chat":"Instance","ClickDetector":"Instance","DragDetector":"ClickDetector","Clouds":"Instance","ClusterPacketCache":"Instance","Collaborator":"Instance","CollaboratorsService":"Instance","CollectionService":"Instance","Configuration":"Instance","ConfigureServerService":"Instance","Constraint":"Instance","AlignOrientation":"Constraint","AlignPosition":"Constraint","AngularVelocity":"Constraint","BallSocketConstraint":"Constraint","HingeConstraint":"Constraint","LineForce":"Constraint","LinearVelocity":"Constraint","PlaneConstraint":"Constraint","Plane":"PlaneConstraint","RigidConstraint":"Constraint","RodConstraint":"Constraint","RopeConstraint":"Constraint","SlidingBallConstraint":"Constraint","CylindricalConstraint":"SlidingBallConstraint","PrismaticConstraint":"SlidingBallConstraint","SpringConstraint":"Constraint","Torque":"Constraint","TorsionSpringConstraint":"Constraint","UniversalConstraint":"Constraint","VectorForce":"Constraint","ContentProvider":"Instance","ContextActionService":"Instance","Controller":"Instance","HumanoidController":"Controller","SkateboardController":"Controller","VehicleController":"Controller","ControllerBase":"Instance","AirController":"ControllerBase","ClimbController":"ControllerBase","GroundController":"ControllerBase","SwimController":"ControllerBase","ControllerManager":"Instance","ControllerService":"Instance","CookiesService":"Instance","CorePackages":"Instance","CoreScriptDebuggingManagerHelper":"Instance","CoreScriptSyncService":"Instance","CrossDMScriptChangeListener":"Instance","CustomEvent":"Instance","CustomEventReceiver":"Instance","DataModelMesh":"Instance","BevelMesh":"DataModelMesh","BlockMesh":"BevelMesh","CylinderMesh":"BevelMesh","FileMesh":"DataModelMesh","SpecialMesh":"FileMesh","DataModelSession":"Instance","DataStoreIncrementOptions":"Instance","DataStoreInfo":"Instance","DataStoreKey":"Instance","DataStoreKeyInfo":"Instance","DataStoreObjectVersionInfo":"Instance","DataStoreOptions":"Instance","DataStoreService":"Instance","DataStoreSetOptions":"Instance","Debris":"Instance","DebugSettings":"Instance","DebuggablePluginWatcher":"Instance","DebuggerBreakpoint":"Instance","DebuggerConnection":"Instance","LocalDebuggerConnection":"DebuggerConnection","DebuggerConnectionManager":"Instance","DebuggerLuaResponse":"Instance","DebuggerManager":"Instance","DebuggerUIService":"Instance","DebuggerVariable":"Instance","DebuggerWatch":"Instance","DeviceIdService":"Instance","Dialog":"Instance","DialogChoice":"Instance","DraftsService":"Instance","Dragger":"Instance","DraggerService":"Instance","EulerRotationCurve":"Instance","EventIngestService":"Instance","ExperienceAuthService":"Instance","ExperienceInviteOptions":"Instance","ExperienceNotificationService":"Instance","Explosion":"Instance","FaceAnimatorService":"Instance","FaceControls":"Instance","FaceInstance":"Instance","Decal":"FaceInstance","Texture":"Decal","FacialAnimationRecordingService":"Instance","FacialAnimationStreamingServiceStats":"Instance","FacialAnimationStreamingServiceV2":"Instance","FacialAnimationStreamingSubsessionStats":"Instance","Feature":"Instance","Hole":"Feature","MotorFeature":"Feature","File":"Instance","Fire":"Instance","FlagStandService":"Instance","FloatCurve":"Instance","FlyweightService":"Instance","CSGDictionaryService":"FlyweightService","NonReplicatedCSGDictionaryService":"FlyweightService","Folder":"Instance","ForceField":"Instance","FriendService":"Instance","FunctionalTest":"Instance","GamePassService":"Instance","GameSettings":"Instance","GamepadService":"Instance","Geometry":"Instance","GeometryService":"Instance","GetTextBoundsParams":"Instance","GlobalDataStore":"Instance","DataStore":"GlobalDataStore","OrderedDataStore":"GlobalDataStore","GroupService":"Instance","GuiBase":"Instance","GuiBase2d":"GuiBase","GuiObject":"GuiBase2d","CanvasGroup":"GuiObject","Frame":"GuiObject","GuiButton":"GuiObject","ImageButton":"GuiButton","TextButton":"GuiButton","GuiLabel":"GuiObject","ImageLabel":"GuiLabel","TextLabel":"GuiLabel","ScrollingFrame":"GuiObject","TextBox":"GuiObject","VideoFrame":"GuiObject","ViewportFrame":"GuiObject","LayerCollector":"GuiBase2d","BillboardGui":"LayerCollector","PluginGui":"LayerCollector","DockWidgetPluginGui":"PluginGui","QWidgetPluginGui":"PluginGui","ScreenGui":"LayerCollector","GuiMain":"ScreenGui","SurfaceGuiBase":"LayerCollector","AdGui":"SurfaceGuiBase","SurfaceGui":"SurfaceGuiBase","GuiBase3d":"GuiBase","FloorWire":"GuiBase3d","InstanceAdornment":"GuiBase3d","SelectionBox":"InstanceAdornment","PVAdornment":"GuiBase3d","HandleAdornment":"PVAdornment","BoxHandleAdornment":"HandleAdornment","ConeHandleAdornment":"HandleAdornment","CylinderHandleAdornment":"HandleAdornment","ImageHandleAdornment":"HandleAdornment","LineHandleAdornment":"HandleAdornment","SphereHandleAdornment":"HandleAdornment","WireframeHandleAdornment":"HandleAdornment","ParabolaAdornment":"PVAdornment","SelectionSphere":"PVAdornment","PartAdornment":"GuiBase3d","HandlesBase":"PartAdornment","ArcHandles":"HandlesBase","Handles":"HandlesBase","SurfaceSelection":"PartAdornment","SelectionLasso":"GuiBase3d","SelectionPartLasso":"SelectionLasso","SelectionPointLasso":"SelectionLasso","GuiService":"Instance","GuidRegistryService":"Instance","HapticService":"Instance","HeightmapImporterService":"Instance","HiddenSurfaceRemovalAsset":"Instance","Highlight":"Instance","Hopper":"Instance","HttpRbxApiService":"Instance","HttpRequest":"Instance","HttpService":"Instance","Humanoid":"Instance","HumanoidDescription":"Instance","IKControl":"Instance","ILegacyStudioBridge":"Instance","LegacyStudioBridge":"ILegacyStudioBridge","IXPService":"Instance","AssetImportSession":"ImportSession","IncrementalPatchBuilder":"Instance","InputObject":"Instance","InsertService":"Instance","JointInstance":"Instance","DynamicRotate":"JointInstance","RotateP":"DynamicRotate","RotateV":"DynamicRotate","Glue":"JointInstance","ManualSurfaceJointInstance":"JointInstance","ManualGlue":"ManualSurfaceJointInstance","ManualWeld":"ManualSurfaceJointInstance","Motor":"JointInstance","Motor6D":"Motor","Rotate":"JointInstance","Snap":"JointInstance","VelocityMotor":"JointInstance","Weld":"JointInstance","JointsService":"Instance","KeyboardService":"Instance","Keyframe":"Instance","KeyframeMarker":"Instance","KeyframeSequenceProvider":"Instance","LanguageService":"Instance","Light":"Instance","PointLight":"Light","SpotLight":"Light","SurfaceLight":"Light","Lighting":"Instance","LiveScriptingService":"Instance","LocalStorageService":"Instance","AppStorageService":"LocalStorageService","UserStorageService":"LocalStorageService","LocalizationService":"Instance","LocalizationTable":"Instance","CloudLocalizationTable":"LocalizationTable","LodDataEntity":"Instance","LodDataService":"Instance","LogService":"Instance","LoginService":"Instance","LuaSettings":"Instance","LuaSourceContainer":"Instance","BaseScript":"LuaSourceContainer","CoreScript":"BaseScript","Script":"BaseScript","LocalScript":"Script","ModuleScript":"LuaSourceContainer","LuaWebService":"Instance","LuauScriptAnalyzerService":"Instance","MarkerCurve":"Instance","MarketplaceService":"Instance","MaterialGenerationService":"Instance","MaterialService":"Instance","MaterialVariant":"Instance","MemStorageConnection":"Instance","MemStorageService":"Instance","MemoryStoreHashMap":"Instance","MemoryStoreQueue":"Instance","MemoryStoreService":"Instance","MemoryStoreSortedMap":"Instance","Message":"Instance","Hint":"Message","MessageBusConnection":"Instance","MessageBusService":"Instance","MessagingService":"Instance","MetaBreakpoint":"Instance","MetaBreakpointContext":"Instance","MetaBreakpointManager":"Instance","Mouse":"Instance","PlayerMouse":"Mouse","PluginMouse":"Mouse","MouseService":"Instance","MultipleDocumentInterfaceInstance":"Instance","NetworkMarker":"Instance","NetworkPeer":"Instance","NetworkClient":"NetworkPeer","NetworkServer":"NetworkPeer","NetworkReplicator":"Instance","ClientReplicator":"NetworkReplicator","ServerReplicator":"NetworkReplicator","NetworkSettings":"Instance","NoCollisionConstraint":"Instance","NotificationService":"Instance","OmniRecommendationsService":"Instance","OpenCloudApiV1":"Instance","OpenCloudService":"Instance","PVInstance":"Instance","BasePart":"PVInstance","CornerWedgePart":"BasePart","FormFactorPart":"BasePart","Part":"FormFactorPart","FlagStand":"Part","Platform":"Part","Seat":"Part","SkateboardPlatform":"Part","SpawnLocation":"Part","WedgePart":"FormFactorPart","Terrain":"BasePart","TriangleMeshPart":"BasePart","MeshPart":"TriangleMeshPart","PartOperation":"TriangleMeshPart","IntersectOperation":"PartOperation","NegateOperation":"PartOperation","UnionOperation":"PartOperation","TrussPart":"BasePart","VehicleSeat":"BasePart","Camera":"PVInstance","Model":"PVInstance","Actor":"Model","BackpackItem":"Model","HopperBin":"BackpackItem","Tool":"BackpackItem","Flag":"Tool","Status":"Model","WorldRoot":"Model","Workspace":"WorldRoot","WorldModel":"WorldRoot","PackageLink":"Instance","PackageService":"Instance","PackageUIService":"Instance","Pages":"Instance","AudioPages":"Pages","CatalogPages":"Pages","DataStoreKeyPages":"Pages","DataStoreListingPages":"Pages","DataStorePages":"Pages","DataStoreVersionPages":"Pages","FriendPages":"Pages","InventoryPages":"Pages","OutfitPages":"Pages","StandardPages":"Pages","PartOperationAsset":"Instance","ParticleEmitter":"Instance","PatchBundlerFileWatch":"Instance","PatchMapping":"Instance","Path":"Instance","PathfindingLink":"Instance","PathfindingModifier":"Instance","PathfindingService":"Instance","PausedState":"Instance","PausedStateBreakpoint":"PausedState","PausedStateException":"PausedState","PermissionsService":"Instance","PhysicsService":"Instance","PhysicsSettings":"Instance","PlaceStatsService":"Instance","PlacesService":"Instance","PlatformFriendsService":"Instance","Player":"Instance","PlayerEmulatorService":"Instance","PlayerScripts":"Instance","Players":"Instance","Plugin":"Instance","PluginAction":"Instance","PluginCapabilities":"Instance","PluginDebugService":"Instance","PluginDragEvent":"Instance","PluginGuiService":"Instance","PluginManagementService":"Instance","PluginManager":"Instance","PluginManagerInterface":"Instance","PluginMenu":"Instance","PluginPolicyService":"Instance","PluginToolbar":"Instance","PluginToolbarButton":"Instance","PointsService":"Instance","PolicyService":"Instance","PoseBase":"Instance","NumberPose":"PoseBase","Pose":"PoseBase","PostEffect":"Instance","BloomEffect":"PostEffect","BlurEffect":"PostEffect","ColorCorrectionEffect":"PostEffect","DepthOfFieldEffect":"PostEffect","SunRaysEffect":"PostEffect","ProcessInstancePhysicsService":"Instance","ProximityPrompt":"Instance","ProximityPromptService":"Instance","PublishService":"Instance","RbxAnalyticsService":"Instance","ReflectionMetadata":"Instance","ReflectionMetadataCallbacks":"Instance","ReflectionMetadataClasses":"Instance","ReflectionMetadataEnums":"Instance","ReflectionMetadataEvents":"Instance","ReflectionMetadataFunctions":"Instance","ReflectionMetadataItem":"Instance","ReflectionMetadataClass":"ReflectionMetadataItem","ReflectionMetadataEnum":"ReflectionMetadataItem","ReflectionMetadataEnumItem":"ReflectionMetadataItem","ReflectionMetadataMember":"ReflectionMetadataItem","ReflectionMetadataProperties":"Instance","ReflectionMetadataYieldFunctions":"Instance","RemoteCursorService":"Instance","RemoteDebuggerServer":"Instance","RemoteFunction":"Instance","RenderSettings":"Instance","RenderingTest":"Instance","ReplicatedFirst":"Instance","ReplicatedStorage":"Instance","RobloxPluginGuiService":"Instance","RobloxReplicatedStorage":"Instance","RobloxServerStorage":"Instance","RomarkService":"Instance","RotationCurve":"Instance","RtMessagingService":"Instance","RunService":"Instance","RuntimeScriptService":"Instance","SafetyService":"Instance","ScreenshotHud":"Instance","ScriptBuilder":"Instance","SyncScriptBuilder":"ScriptBuilder","ScriptChangeService":"Instance","ScriptCloneWatcher":"Instance","ScriptCloneWatcherHelper":"Instance","ScriptCommitService":"Instance","ScriptContext":"Instance","ScriptDebugger":"Instance","ScriptDocument":"Instance","ScriptEditorService":"Instance","ScriptRegistrationService":"Instance","ScriptRuntime":"Instance","ScriptService":"Instance","Selection":"Instance","SelectionHighlightManager":"Instance","SensorBase":"Instance","BuoyancySensor":"SensorBase","ControllerSensor":"SensorBase","ControllerPartSensor":"ControllerSensor","ServerScriptService":"Instance","ServerStorage":"Instance","ServiceProvider":"Instance","DataModel":"ServiceProvider","GenericSettings":"ServiceProvider","GlobalSettings":"GenericSettings","UserSettings":"GenericSettings","ServiceVisibilityService":"Instance","SessionService":"Instance","SharedTableRegistry":"Instance","Sky":"Instance","Smoke":"Instance","SmoothVoxelsUpgraderService":"Instance","SocialService":"Instance","Sound":"Instance","SoundEffect":"Instance","ChorusSoundEffect":"SoundEffect","CompressorSoundEffect":"SoundEffect","CustomSoundEffect":"SoundEffect","AssetSoundEffect":"CustomSoundEffect","ChannelSelectorSoundEffect":"CustomSoundEffect","DistortionSoundEffect":"SoundEffect","EchoSoundEffect":"SoundEffect","EqualizerSoundEffect":"SoundEffect","FlangeSoundEffect":"SoundEffect","PitchShiftSoundEffect":"SoundEffect","ReverbSoundEffect":"SoundEffect","TremoloSoundEffect":"SoundEffect","SoundGroup":"Instance","SoundService":"Instance","Sparkles":"Instance","SpawnerService":"Instance","StackFrame":"Instance","StandalonePluginScripts":"Instance","StarterGear":"Instance","StarterPack":"Instance","StarterPlayer":"Instance","StarterPlayerScripts":"Instance","StarterCharacterScripts":"StarterPlayerScripts","Stats":"Instance","StatsItem":"Instance","RunningAverageItemDouble":"StatsItem","RunningAverageItemInt":"StatsItem","RunningAverageTimeIntervalItem":"StatsItem","TotalCountTimeIntervalItem":"StatsItem","StopWatchReporter":"Instance","Studio":"Instance","StudioAssetService":"Instance","StudioCallout":"Instance","StudioData":"Instance","StudioDeviceEmulatorService":"Instance","StudioObjectBase":"Instance","StudioWidget":"StudioObjectBase","StudioPublishService":"Instance","StudioScriptDebugEventListener":"Instance","StudioSdkService":"Instance","StudioService":"Instance","StudioTheme":"Instance","StyleBase":"Instance","StyleRule":"StyleBase","StyleSheet":"StyleBase","StyleDerive":"Instance","StyleLink":"Instance","StylingService":"Instance","SurfaceAppearance":"Instance","TaskScheduler":"Instance","Team":"Instance","TeamCreateData":"Instance","TeamCreatePublishService":"Instance","TeamCreateService":"Instance","Teams":"Instance","TeleportAsyncResult":"Instance","TeleportOptions":"Instance","TeleportService":"Instance","TemporaryCageMeshProvider":"Instance","TemporaryScriptService":"Instance","TerrainDetail":"Instance","TerrainRegion":"Instance","TestService":"Instance","TextBoxService":"Instance","TextChannel":"Instance","TextChatCommand":"Instance","TextChatConfigurations":"Instance","BubbleChatConfiguration":"TextChatConfigurations","ChatInputBarConfiguration":"TextChatConfigurations","ChatWindowConfiguration":"TextChatConfigurations","TextChatMessage":"Instance","TextChatMessageProperties":"Instance","BubbleChatMessageProperties":"TextChatMessageProperties","TextChatService":"Instance","TextFilterResult":"Instance","TextFilterTranslatedResult":"Instance","TextService":"Instance","TextSource":"Instance","ThirdPartyUserService":"Instance","ThreadState":"Instance","TimerService":"Instance","ToastNotificationService":"Instance","TouchInputService":"Instance","TouchTransmitter":"Instance","TracerService":"Instance","TrackerLodController":"Instance","TrackerStreamAnimation":"Instance","Trail":"Instance","Translator":"Instance","TutorialService":"Instance","TweenBase":"Instance","Tween":"TweenBase","TweenService":"Instance","UGCAvatarService":"Instance","UGCValidationService":"Instance","UIBase":"Instance","UIComponent":"UIBase","UIConstraint":"UIComponent","UIAspectRatioConstraint":"UIConstraint","UISizeConstraint":"UIConstraint","UITextSizeConstraint":"UIConstraint","UICorner":"UIComponent","UIGradient":"UIComponent","UILayout":"UIComponent","UIGridStyleLayout":"UILayout","UIGridLayout":"UIGridStyleLayout","UIListLayout":"UIGridStyleLayout","UIPageLayout":"UIGridStyleLayout","UITableLayout":"UIGridStyleLayout","UIPadding":"UIComponent","UIScale":"UIComponent","UIStroke":"UIComponent","UnvalidatedAssetService":"Instance","UserGameSettings":"Instance","UserInputService":"Instance","UserService":"Instance","VRService":"Instance","VRStatusService":"Instance","ValueBase":"Instance","BinaryStringValue":"ValueBase","BoolValue":"ValueBase","BrickColorValue":"ValueBase","CFrameValue":"ValueBase","Color3Value":"ValueBase","DoubleConstrainedValue":"ValueBase","IntConstrainedValue":"ValueBase","IntValue":"ValueBase","NumberValue":"ValueBase","ObjectValue":"ValueBase","RayValue":"ValueBase","StringValue":"ValueBase","Vector3Value":"ValueBase","Vector3Curve":"Instance","VersionControlService":"Instance","VideoCaptureService":"Instance","VideoService":"Instance","VirtualInputManager":"Instance","VirtualUser":"Instance","VisibilityCheckDispatcher":"Instance","Visit":"Instance","VoiceChatService":"Instance","WeldConstraint":"Instance","Wire":"Instance","Object":"<<<ROOT>>>","BaseRemoteEvent":"Instance","ImportSession":"Instance"},"properties":{"Instance.Parent":"Instance","Accoutrement.AttachmentForward":"Vector3","Accoutrement.AttachmentPoint":"CFrame","Accoutrement.AttachmentPos":"Vector3","Accoutrement.AttachmentRight":"Vector3","Accoutrement.AttachmentUp":"Vector3","AnimationStreamTrack.Animation":"TrackerStreamAnimation","AnimationTrack.Animation":"Animation","Animator.RootMotion":"CFrame","Atmosphere.Color":"Color3","Atmosphere.Decay":"Color3","Attachment.Axis":"Vector3","Attachment.CFrame":"CFrame","Attachment.Orientation":"Vector3","Attachment.Position":"Vector3","Attachment.Rotation":"Vector3","Attachment.SecondaryAxis":"Vector3","Attachment.WorldAxis":"Vector3","Attachment.WorldCFrame":"CFrame","Attachment.WorldOrientation":"Vector3","Attachment.WorldPosition":"Vector3","Attachment.WorldRotation":"Vector3","Attachment.WorldSecondaryAxis":"Vector3","Bone.Transform":"CFrame","Bone.TransformedCFrame":"CFrame","Bone.TransformedWorldCFrame":"CFrame","AudioDeviceInput.Player":"Player","AudioDeviceOutput.Player":"Player","AudioEmitter.DistanceAttenuationBounds":"NumberRange","AudioEmitter.PositionInstance":"Instance","AudioEqualizer.MidRange":"NumberRange","AudioListener.PositionInstance":"Instance","AudioPlayer.LoopRegion":"NumberRange","AudioPlayer.PlaybackRegion":"NumberRange","MeshImportData.Dimensions":"Vector3","RootImportData.FileDimensions":"Vector3","CoreGui.SelectionImageObject":"GuiObject","PlayerGui.SelectionImageObject":"GuiObject","StarterGui.StudioDefaultStyleSheet":"StyleSheet","StarterGui.StudioInsertWidgetLayerCollectorAutoLinkStyleSheet":"StyleSheet","BaseWrap.CageOrigin":"CFrame","BaseWrap.CageOriginWorld":"CFrame","BaseWrap.ImportOrigin":"CFrame","BaseWrap.ImportOriginWorld":"CFrame","WrapLayer.BindOffset":"CFrame","WrapLayer.Color":"Color3","WrapLayer.MaxSize":"Vector3","WrapLayer.Offset":"Vector3","WrapLayer.ReferenceOrigin":"CFrame","WrapLayer.ReferenceOriginWorld":"CFrame","WrapTarget.Color":"Color3","Beam.Attachment0":"Attachment","Beam.Attachment1":"Attachment","Beam.Color":"ColorSequence","Beam.Transparency":"NumberSequence","BodyAngularVelocity.AngularVelocity":"Vector3","BodyAngularVelocity.MaxTorque":"Vector3","BodyAngularVelocity.angularvelocity":"Vector3","BodyAngularVelocity.maxTorque":"Vector3","BodyForce.Force":"Vector3","BodyForce.force":"Vector3","BodyGyro.CFrame":"CFrame","BodyGyro.MaxTorque":"Vector3","BodyGyro.cframe":"CFrame","BodyGyro.maxTorque":"Vector3","BodyPosition.MaxForce":"Vector3","BodyPosition.Position":"Vector3","BodyPosition.maxForce":"Vector3","BodyPosition.position":"Vector3","BodyThrust.Force":"Vector3","BodyThrust.Location":"Vector3","BodyThrust.force":"Vector3","BodyThrust.location":"Vector3","BodyVelocity.MaxForce":"Vector3","BodyVelocity.Velocity":"Vector3","BodyVelocity.maxForce":"Vector3","BodyVelocity.velocity":"Vector3","RocketPropulsion.MaxTorque":"Vector3","RocketPropulsion.Target":"BasePart","RocketPropulsion.TargetOffset":"Vector3","BodyColors.HeadColor":"BrickColor","BodyColors.HeadColor3":"Color3","BodyColors.LeftArmColor":"BrickColor","BodyColors.LeftArmColor3":"Color3","BodyColors.LeftLegColor":"BrickColor","BodyColors.LeftLegColor3":"Color3","BodyColors.RightArmColor":"BrickColor","BodyColors.RightArmColor3":"Color3","BodyColors.RightLegColor":"BrickColor","BodyColors.RightLegColor3":"Color3","BodyColors.TorsoColor":"BrickColor","BodyColors.TorsoColor3":"Color3","Clothing.Color3":"Color3","ShirtGraphic.Color3":"Color3","Skin.SkinColor":"BrickColor","DragDetector.Axis":"Vector3","DragDetector.DragFrame":"CFrame","DragDetector.MaxDragTranslation":"Vector3","DragDetector.MinDragTranslation":"Vector3","DragDetector.Orientation":"Vector3","DragDetector.ReferenceInstance":"Instance","DragDetector.SecondaryAxis":"Vector3","DragDetector.WorldAxis":"Vector3","DragDetector.WorldSecondaryAxis":"Vector3","Clouds.Color":"Color3","Collaborator.CFrame":"CFrame","Collaborator.CollaboratorColor3":"Color3","Constraint.Attachment0":"Attachment","Constraint.Attachment1":"Attachment","Constraint.Color":"BrickColor","AlignOrientation.CFrame":"CFrame","AlignOrientation.LookAtPosition":"Vector3","AlignOrientation.PrimaryAxis":"Vector3","AlignOrientation.SecondaryAxis":"Vector3","AlignPosition.MaxAxesForce":"Vector3","AlignPosition.Position":"Vector3","AngularVelocity.AngularVelocity":"Vector3","LinearVelocity.LineDirection":"Vector3","LinearVelocity.MaxAxesForce":"Vector3","LinearVelocity.MaxPlanarAxesForce":"Vector2","LinearVelocity.PlaneVelocity":"Vector2","LinearVelocity.PrimaryTangentAxis":"Vector3","LinearVelocity.SecondaryTangentAxis":"Vector3","LinearVelocity.VectorVelocity":"Vector3","CylindricalConstraint.WorldRotationAxis":"Vector3","Torque.Torque":"Vector3","VectorForce.Force":"Vector3","AirController.LinearImpulse":"Vector3","ControllerManager.ActiveController":"ControllerBase","ControllerManager.ClimbSensor":"ControllerSensor","ControllerManager.FacingDirection":"Vector3","ControllerManager.GroundSensor":"ControllerSensor","ControllerManager.MovingDirection":"Vector3","ControllerManager.RootPart":"BasePart","ControllerManager.UpDirection":"Vector3","CustomEventReceiver.Source":"Instance","DataModelMesh.Offset":"Vector3","DataModelMesh.Scale":"Vector3","DataModelMesh.VertexColor":"Vector3","Dialog.TriggerOffset":"Vector3","DraggerService.GeometrySnapColor":"Color3","Explosion.Position":"Vector3","Decal.Color3":"Color3","Decal.EmissiveTint":"Color3","Decal.UVOffset":"Vector2","Decal.UVScale":"Vector2","Fire.Color":"Color3","Fire.SecondaryColor":"Color3","Folder.IconTint":"Color3","GetTextBoundsParams.Font":"Font","GuiBase2d.AbsolutePosition":"Vector2","GuiBase2d.AbsoluteSize":"Vector2","GuiBase2d.ClippedRect":"Rect","GuiBase2d.RawRect2D":"Rect","GuiBase2d.RootLocalizationTable":"LocalizationTable","GuiObject.AnchorPoint":"Vector2","GuiObject.BackgroundColor":"BrickColor","GuiObject.BackgroundColor3":"Color3","GuiObject.BorderColor":"BrickColor","GuiObject.BorderColor3":"Color3","GuiObject.NextSelectionDown":"GuiObject","GuiObject.NextSelectionLeft":"GuiObject","GuiObject.NextSelectionRight":"GuiObject","GuiObject.NextSelectionUp":"GuiObject","GuiObject.Position":"UDim2","GuiObject.SelectionImageObject":"GuiObject","GuiObject.SelectionRect2D":"Rect","GuiObject.Size":"UDim2","CanvasGroup.GroupColor3":"Color3","ImageButton.ContentImageSize":"Vector2","ImageButton.ImageColor3":"Color3","ImageButton.ImageRectOffset":"Vector2","ImageButton.ImageRectSize":"Vector2","ImageButton.SliceCenter":"Rect","ImageButton.TileSize":"UDim2","TextButton.FontFace":"Font","TextButton.TextBounds":"Vector2","TextButton.TextColor":"BrickColor","TextButton.TextColor3":"Color3","TextButton.TextStrokeColor3":"Color3","ImageLabel.ContentImageSize":"Vector2","ImageLabel.ImageColor3":"Color3","ImageLabel.ImageRectOffset":"Vector2","ImageLabel.ImageRectSize":"Vector2","ImageLabel.SliceCenter":"Rect","ImageLabel.TileSize":"UDim2","TextLabel.FontFace":"Font","TextLabel.TextBounds":"Vector2","TextLabel.TextColor":"BrickColor","TextLabel.TextColor3":"Color3","TextLabel.TextStrokeColor3":"Color3","ScrollingFrame.AbsoluteCanvasSize":"Vector2","ScrollingFrame.AbsoluteWindowSize":"Vector2","ScrollingFrame.CanvasPosition":"Vector2","ScrollingFrame.CanvasSize":"UDim2","ScrollingFrame.HorizontalBarRect":"Rect","ScrollingFrame.MaxCanvasPosition":"Vector2","ScrollingFrame.ScrollBarImageColor3":"Color3","ScrollingFrame.ScrollVelocity":"Vector2","ScrollingFrame.VerticalBarRect":"Rect","TextBox.FontFace":"Font","TextBox.PlaceholderColor3":"Color3","TextBox.TextBounds":"Vector2","TextBox.TextColor":"BrickColor","TextBox.TextColor3":"Color3","TextBox.TextStrokeColor3":"Color3","VideoFrame.Resolution":"Vector2","ViewportFrame.Ambient":"Color3","ViewportFrame.CurrentCamera":"Camera","ViewportFrame.ImageColor3":"Color3","ViewportFrame.LightColor":"Color3","ViewportFrame.LightDirection":"Vector3","BillboardGui.Adornee":"Instance","BillboardGui.ExtentsOffset":"Vector3","BillboardGui.ExtentsOffsetWorldSpace":"Vector3","BillboardGui.PlayerToHideFrom":"Instance","BillboardGui.Size":"UDim2","BillboardGui.SizeOffset":"Vector2","BillboardGui.StudsOffset":"Vector3","BillboardGui.StudsOffsetWorldSpace":"Vector3","PluginGui.Plugin":"Plugin","SurfaceGuiBase.Adornee":"Instance","SurfaceGui.CanvasSize":"Vector2","GuiBase3d.Color":"BrickColor","GuiBase3d.Color3":"Color3","FloorWire.From":"BasePart","FloorWire.TextureSize":"Vector2","FloorWire.To":"BasePart","InstanceAdornment.Adornee":"Instance","SelectionBox.SurfaceColor":"BrickColor","SelectionBox.SurfaceColor3":"Color3","PVAdornment.Adornee":"PVInstance","HandleAdornment.CFrame":"CFrame","HandleAdornment.GizmoReference":"Instance","HandleAdornment.SizeRelativeOffset":"Vector3","BoxHandleAdornment.Size":"Vector3","ImageHandleAdornment.Size":"Vector2","WireframeHandleAdornment.Scale":"Vector3","SelectionSphere.SurfaceColor":"BrickColor","SelectionSphere.SurfaceColor3":"Color3","PartAdornment.Adornee":"BasePart","ArcHandles.Axes":"Axes","Handles.Faces":"Faces","SelectionLasso.Humanoid":"Humanoid","SelectionPartLasso.Part":"BasePart","SelectionPointLasso.Point":"Vector3","GuiService.CoreEffectFolder":"Folder","GuiService.CoreGuiFolder":"Folder","GuiService.SelectedCoreObject":"GuiObject","GuiService.SelectedObject":"GuiObject","GuiService.TopbarInset":"Rect","GuiService.ViewportSizeInMM":"Vector2","Highlight.Adornee":"Instance","Highlight.FillColor":"Color3","Highlight.OutlineColor":"Color3","Humanoid.CameraOffset":"Vector3","Humanoid.LeftLeg":"BasePart","Humanoid.MoveDirection":"Vector3","Humanoid.RightLeg":"BasePart","Humanoid.RootPart":"BasePart","Humanoid.SeatPart":"BasePart","Humanoid.TargetPoint":"Vector3","Humanoid.Torso":"BasePart","Humanoid.WalkToPart":"BasePart","Humanoid.WalkToPoint":"Vector3","HumanoidDescription.HeadColor":"Color3","HumanoidDescription.LeftArmColor":"Color3","HumanoidDescription.LeftLegColor":"Color3","HumanoidDescription.RightArmColor":"Color3","HumanoidDescription.RightLegColor":"Color3","HumanoidDescription.TorsoColor":"Color3","IKControl.ChainRoot":"Instance","IKControl.EndEffector":"Instance","IKControl.EndEffectorOffset":"CFrame","IKControl.Offset":"CFrame","IKControl.Pole":"Instance","IKControl.Target":"Instance","InputObject.Delta":"Vector3","InputObject.Position":"Vector3","JointInstance.C0":"CFrame","JointInstance.C1":"CFrame","JointInstance.Part0":"BasePart","JointInstance.Part1":"BasePart","JointInstance.part1":"BasePart","Glue.F0":"Vector3","Glue.F1":"Vector3","Glue.F2":"Vector3","Glue.F3":"Vector3","Motor6D.Transform":"CFrame","VelocityMotor.Hole":"Hole","Light.Color":"Color3","Lighting.Ambient":"Color3","Lighting.ColorShift_Bottom":"Color3","Lighting.ColorShift_Top":"Color3","Lighting.FogColor":"Color3","Lighting.OutdoorAmbient":"Color3","Lighting.ShadowColor":"Color3","LocalizationTable.Root":"Instance","MaterialVariant.CustomPhysicalProperties":"PhysicalProperties","MaterialVariant.EmissiveTint":"Color3","Mouse.Hit":"CFrame","Mouse.Origin":"CFrame","Mouse.Target":"BasePart","Mouse.TargetFilter":"Instance","Mouse.UnitRay":"Ray","Mouse.hit":"CFrame","Mouse.target":"BasePart","MultipleDocumentInterfaceInstance.FocusedDataModelSession":"DataModelSession","NoCollisionConstraint.Part0":"BasePart","NoCollisionConstraint.Part1":"BasePart","PVInstance.Origin":"CFrame","PVInstance.Pivot Offset":"CFrame","BasePart.AssemblyAngularVelocity":"Vector3","BasePart.AssemblyCenterOfMass":"Vector3","BasePart.AssemblyLinearVelocity":"Vector3","BasePart.AssemblyRootPart":"BasePart","BasePart.BrickColor":"BrickColor","BasePart.CFrame":"CFrame","BasePart.CenterOfMass":"Vector3","BasePart.Color":"Color3","BasePart.CurrentPhysicalProperties":"PhysicalProperties","BasePart.CustomPhysicalProperties":"PhysicalProperties","BasePart.ExtentsCFrame":"CFrame","BasePart.ExtentsSize":"Vector3","BasePart.Orientation":"Vector3","BasePart.PivotOffset":"CFrame","BasePart.Position":"Vector3","BasePart.ResizeableFaces":"Faces","BasePart.RotVelocity":"Vector3","BasePart.Rotation":"Vector3","BasePart.Size":"Vector3","BasePart.Velocity":"Vector3","BasePart.brickColor":"BrickColor","FlagStand.TeamColor":"BrickColor","Seat.Occupant":"Humanoid","SkateboardPlatform.Controller":"SkateboardController","SkateboardPlatform.ControllingHumanoid":"Humanoid","SpawnLocation.TeamColor":"BrickColor","Terrain.MaxExtents":"Region3int16","Terrain.WaterColor":"Color3","TriangleMeshPart.MeshSize":"Vector3","TriangleMeshPart.UnscaledCofm":"Vector3","TriangleMeshPart.UnscaledVolInertiaDiags":"Vector3","TriangleMeshPart.UnscaledVolInertiaOffDiags":"Vector3","MeshPart.JointOffset":"Vector3","VehicleSeat.Occupant":"Humanoid","Camera.CFrame":"CFrame","Camera.CameraSubject":"Instance","Camera.CoordinateFrame":"CFrame","Camera.Focus":"CFrame","Camera.ViewportSize":"Vector2","Camera.focus":"CFrame","Model.PrimaryPart":"BasePart","Model.WorldPivot":"CFrame","Tool.Grip":"CFrame","Tool.GripForward":"Vector3","Tool.GripPos":"Vector3","Tool.GripRight":"Vector3","Tool.GripUp":"Vector3","Flag.TeamColor":"BrickColor","WorldRoot.GravityDirection":"Vector3","WorldRoot.WindDirection":"Vector3","Workspace.CurrentCamera":"Camera","Workspace.GlobalWind":"Vector3","Workspace.InsertPoint":"Vector3","Workspace.Terrain":"Terrain","ParticleEmitter.Acceleration":"Vector3","ParticleEmitter.AlphaErosion":"NumberSequence","ParticleEmitter.BaseWarpStrength":"NumberSequence","ParticleEmitter.Color":"ColorSequence","ParticleEmitter.DetailRotSpeed":"NumberRange","ParticleEmitter.DetailRotation":"NumberRange","ParticleEmitter.DetailScrollSpeedX":"NumberSequence","ParticleEmitter.DetailScrollSpeedY":"NumberSequence","ParticleEmitter.DetailSize":"NumberSequence","ParticleEmitter.DetailSquash":"NumberSequence","ParticleEmitter.DetailWarpStrength":"NumberSequence","ParticleEmitter.FlipbookFramerate":"NumberRange","ParticleEmitter.Lifetime":"NumberRange","ParticleEmitter.RotSpeed":"NumberRange","ParticleEmitter.Rotation":"NumberRange","ParticleEmitter.Size":"NumberSequence","ParticleEmitter.Speed":"NumberRange","ParticleEmitter.SpreadAngle":"Vector2","ParticleEmitter.Squash":"NumberSequence","ParticleEmitter.Transparency":"NumberSequence","ParticleEmitter.WarpRotSpeed":"NumberRange","ParticleEmitter.WarpRotation":"NumberRange","ParticleEmitter.WarpScrollSpeedX":"NumberSequence","ParticleEmitter.WarpScrollSpeedY":"NumberSequence","ParticleEmitter.WarpSize":"NumberSequence","ParticleEmitter.WarpSquash":"NumberSequence","PathfindingLink.Attachment0":"Attachment","PathfindingLink.Attachment1":"Attachment","PausedStateBreakpoint.Breakpoint":"Breakpoint","Player.Character":"Model","Player.ReplicationFocus":"Instance","Player.RespawnLocation":"SpawnLocation","Player.Team":"Team","Player.TeamColor":"BrickColor","Players.LocalPlayer":"Player","Players.localPlayer":"Player","Plugin.MultipleDocumentInterfaceInstance":"MultipleDocumentInterfaceInstance","PluginDragEvent.Position":"Vector2","Pose.CFrame":"CFrame","ColorCorrectionEffect.TintColor":"Color3","ProximityPrompt.RootLocalizationTable":"LocalizationTable","ProximityPrompt.UIOffset":"Vector2","RenderingTest.CFrame":"CFrame","RenderingTest.Orientation":"Vector3","RenderingTest.Position":"Vector3","ScreenshotHud.CameraButtonPosition":"UDim2","ScreenshotHud.CloseButtonPosition":"UDim2","ScriptDebugger.Script":"Instance","Selection.ActiveInstance":"Instance","ControllerPartSensor.HitFrame":"CFrame","ControllerPartSensor.HitNormal":"Vector3","ControllerPartSensor.SensedPart":"BasePart","DataModel.RunService":"RunService","DataModel.lighting":"Instance","DataModel.Workspace":"Workspace","DataModel.workspace":"Workspace","Sky.SkyboxOrientation":"Vector3","Smoke.Color":"Color3","Sound.LoopRegion":"NumberRange","Sound.PlaybackRegion":"NumberRange","Sound.SoundGroup":"SoundGroup","CompressorSoundEffect.SideChain":"Instance","SoundService.ListenerCFrame":"CFrame","SoundService.ListenerObject":"Instance","Sparkles.Color":"Color3","Sparkles.SparkleColor":"Color3","StackFrame.Globals":"DebuggerVariable","StackFrame.Locals":"DebuggerVariable","StackFrame.Upvalues":"DebuggerVariable","StarterPlayer.PlaceAvatarRules":"Instance","Studio.Active Color":"Color3","Studio.Active Hover Over Color":"Color3","Studio.Background Color":"Color3","Studio.Bool Color":"Color3","Studio.Bracket Color":"Color3","Studio.Built-in Function Color":"Color3","Studio.Comment Color":"Color3","Studio.Current Line Highlight Color":"Color3","Studio.Debugger Current Line Color":"Color3","Studio.Debugger Error Line Color":"Color3","Studio.Doc View Code Background Color":"Color3","Studio.DraggerActiveColor":"Color3","Studio.DraggerPassiveColor":"Color3","Studio.Error Color":"Color3","Studio.Find Selection Background Color":"Color3","Studio.Function Name Color":"Color3","Studio.HintColor":"Color3","Studio.Hover Over Color":"Color3","Studio.IndentationRulerColor":"Color3","Studio.InformationColor":"Color3","Studio.Keyword Color":"Color3","Studio.Luau Keyword Color":"Color3","Studio.Matching Word Background Color":"Color3","Studio.Menu Item Background Color":"Color3","Studio.Method Color":"Color3","Studio.Number Color":"Color3","Studio.Operator Color":"Color3","Studio.Pivot Snap To Geometry Color":"Color3","Studio.Primary Text Color":"Color3","Studio.Property Color":"Color3","Studio.ReviewableChangeAddedTextColor":"Color3","Studio.ReviewableChangeRemovedTextColor":"Color3","Studio.Ruler Color":"Color3","Studio.ScriptEditorMenuBorderColor":"Color3","Studio.Script Editor Scrollbar Background Color":"Color3","Studio.Script Editor Scrollbar Handle Color":"Color3","Studio.Secondary Text Color":"Color3","Studio.Select Color":"Color3","Studio.Select/Hover Color":"Color3","Studio.Selected Menu Item Background Color":"Color3","Studio.Selected Text Color":"Color3","Studio.Selection Background Color":"Color3","Studio.Selection Color":"Color3","Studio.String Color":"Color3","Studio.\"TODO\" Color":"Color3","Studio.Text Color":"Color3","Studio.Theme":"StudioTheme","Studio.TypeColor":"Color3","Studio.VAxisColor":"Color3","Studio.Warning Color":"Color3","Studio.Whitespace Color":"Color3","Studio.XAxisColor":"Color3","Studio.YAxisColor":"Color3","Studio.ZAxisColor":"Color3","Studio.\"function\" Color":"Color3","Studio.\"local\" Color":"Color3","Studio.\"nil\" Color":"Color3","Studio.\"self\" Color":"Color3","StudioCallout.AnchorPoint":"Vector2","StudioService.ActiveScript":"Instance","StudioService.HoverInstance":"Instance","StyleDerive.StyleSheet":"StyleSheet","StyleLink.StyleSheet":"StyleSheet","SurfaceAppearance.Color":"Color3","SurfaceAppearance.EmissiveTint":"Color3","Team.TeamColor":"BrickColor","TerrainDetail.EmissiveTint":"Color3","TerrainRegion.SizeInCells":"Vector3","TextChannel.DirectChatRequester":"Player","BubbleChatConfiguration.BackgroundColor3":"Color3","BubbleChatConfiguration.FontFace":"Font","BubbleChatConfiguration.LocalPlayerStudsOffset":"Vector3","BubbleChatConfiguration.TextColor3":"Color3","ChatInputBarConfiguration.AbsolutePosition":"Vector2","ChatInputBarConfiguration.AbsolutePositionWrite":"Vector2","ChatInputBarConfiguration.AbsoluteSize":"Vector2","ChatInputBarConfiguration.AbsoluteSizeWrite":"Vector2","ChatInputBarConfiguration.BackgroundColor3":"Color3","ChatInputBarConfiguration.FontFace":"Font","ChatInputBarConfiguration.PlaceholderColor3":"Color3","ChatInputBarConfiguration.TargetTextChannel":"TextChannel","ChatInputBarConfiguration.TextBox":"TextBox","ChatInputBarConfiguration.TextColor3":"Color3","ChatInputBarConfiguration.TextStrokeColor3":"Color3","ChatWindowConfiguration.AbsolutePosition":"Vector2","ChatWindowConfiguration.AbsolutePositionWrite":"Vector2","ChatWindowConfiguration.AbsoluteSize":"Vector2","ChatWindowConfiguration.AbsoluteSizeWrite":"Vector2","ChatWindowConfiguration.BackgroundColor3":"Color3","ChatWindowConfiguration.FontFace":"Font","ChatWindowConfiguration.TextColor3":"Color3","ChatWindowConfiguration.TextStrokeColor3":"Color3","TextChatMessage.BubbleChatMessageProperties":"BubbleChatMessageProperties","TextChatMessage.TextChannel":"TextChannel","TextChatMessage.TextSource":"TextSource","TextChatMessage.Timestamp":"DateTime","BubbleChatMessageProperties.BackgroundColor3":"Color3","BubbleChatMessageProperties.FontFace":"Font","BubbleChatMessageProperties.TextColor3":"Color3","TextFilterTranslatedResult.SourceText":"TextFilterResult","Trail.Attachment0":"Attachment","Trail.Attachment1":"Attachment","Trail.Color":"ColorSequence","Trail.Transparency":"NumberSequence","Trail.WidthScale":"NumberSequence","Tween.Instance":"Instance","Tween.TweenInfo":"TweenInfo","UISizeConstraint.MaxSize":"Vector2","UISizeConstraint.MinSize":"Vector2","UICorner.BottomLeftRadius":"UDim","UICorner.BottomRightRadius":"UDim","UICorner.CornerRadius":"UDim","UICorner.TopLeftRadius":"UDim","UICorner.TopRightRadius":"UDim","UIGradient.Color":"ColorSequence","UIGradient.Offset":"Vector2","UIGradient.Transparency":"NumberSequence","UIGridStyleLayout.AbsoluteContentSize":"Vector2","UIGridLayout.AbsoluteCellCount":"Vector2","UIGridLayout.AbsoluteCellSize":"Vector2","UIGridLayout.CellPadding":"UDim2","UIGridLayout.CellSize":"UDim2","UIListLayout.Padding":"UDim","UIPageLayout.CurrentPage":"GuiObject","UIPageLayout.Padding":"UDim","UITableLayout.Padding":"UDim2","UIPadding.PaddingBottom":"UDim","UIPadding.PaddingLeft":"UDim","UIPadding.PaddingRight":"UDim","UIPadding.PaddingTop":"UDim","UIStroke.BorderOffset":"UDim","UIStroke.Color":"Color3","UserGameSettings.MouseSensitivityFirstPerson":"Vector2","UserGameSettings.MouseSensitivityThirdPerson":"Vector2","UserGameSettings.StartScreenPosition":"Vector2","UserGameSettings.StartScreenSize":"Vector2","UserInputService.BottomBarSize":"Vector2","UserInputService.NavBarSize":"Vector2","UserInputService.OnScreenKeyboardPosition":"Vector2","UserInputService.OnScreenKeyboardSize":"Vector2","UserInputService.RightBarSize":"Vector2","UserInputService.StatusBarSize":"Vector2","UserInputService.UserHeadCFrame":"CFrame","VRService.PointerHitCFrame":"CFrame","BrickColorValue.Value":"BrickColor","CFrameValue.Value":"CFrame","Color3Value.Value":"Color3","ObjectValue.Value":"Instance","RayValue.Value":"Ray","Vector3Value.Value":"Vector3","WeldConstraint.Part0":"BasePart","WeldConstraint.Part1":"BasePart","Wire.SourceInstance":"Instance","Wire.TargetInstance":"Instance"},"returns":{"Instance.Clone":"Instance","Instance.FindFirstAncestor":"Instance","Instance.FindFirstAncestorOfClass":"Instance","Instance.FindFirstAncestorWhichIsA":"Instance","Instance.FindFirstChild":"Instance","Instance.FindFirstChildOfClass":"Instance","Instance.FindFirstChildWhichIsA":"Instance","Instance.FindFirstDescendant":"Instance","Instance.GetActor":"Actor","Instance.GetAttributeChangedSignal":"RBXScriptSignal","Instance.GetStyledPropertyChangedSignal":"RBXScriptSignal","Instance.WaitForChild":"Instance","Instance.clone":"Instance","Instance.findFirstChild":"Instance","AnimationClipProvider.GetAnimatedImageClipsChangedSignal":"RBXScriptSignal","AnimationClipProvider.GetAnimationClip":"AnimationClip","AnimationClipProvider.GetAnimationClipById":"AnimationClip","AnimationClipProvider.GetAnimationClipAsync":"AnimationClip","AnimationClipProvider.GetAnimations":"Instance","AnimationClipProvider.GetAnimationsAsync":"Instance","AnimationClipProvider.ReloadAnimationClipAsync":"AnimationClip","AnimationController.LoadAnimation":"AnimationTrack","AnimationTrack.GetMarkerReachedSignal":"RBXScriptSignal","AnimationTrack.GetTargetInstance":"Instance","Animator.GetTrackByAnimationId":"AnimationTrack","Animator.LoadAnimation":"AnimationTrack","Animator.LoadAnimationCoreScript":"AnimationTrack","Animator.LoadStreamAnimation":"AnimationStreamTrack","Animator.LoadStreamAnimationForSelfieView_deprecated":"AnimationStreamTrack","Animator.LoadStreamAnimationV2":"AnimationStreamTrack","AssetImportService.StartSessionWithPath":"AssetImportSession","AssetImportService.StartSessionWithPathAsync":"AssetImportSession","AssetService.DeserializeInstance":"Instance","AssetService.CreateDecalAsync":"Decal","AssetService.CreateMeshPartAsync":"MeshPart","AssetService.CreateSurfaceAppearanceAsync":"SurfaceAppearance","AssetService.CreateTextureAsync":"Texture","AssetService.GetGamePlacesAsync":"Instance","AssetService.LoadAssetAsync":"Instance","AssetService.SearchAudio":"AudioPages","AssetService.SearchAudioAsync":"AudioPages","Attachment.GetAxis":"Vector3","Attachment.GetSecondaryAxis":"Vector3","AvatarEditorService.CheckApplyDefaultClothing":"HumanoidDescription","AvatarEditorService.CheckApplyDefaultClothingAsync":"HumanoidDescription","AvatarEditorService.ConformToAvatarRules":"HumanoidDescription","AvatarEditorService.ConformToAvatarRulesAsync":"HumanoidDescription","AvatarEditorService.GetBundlesByAssetIdAsync":"CatalogPages","AvatarEditorService.GetInventory":"InventoryPages","AvatarEditorService.GetInventoryAsync":"InventoryPages","AvatarEditorService.GetOutfits":"OutfitPages","AvatarEditorService.GetOutfitsAsync":"OutfitPages","AvatarEditorService.SearchCatalog":"CatalogPages","AvatarEditorService.SearchCatalogAsync":"CatalogPages","AvatarImportService.ImportFBXAnimationFromFilePathUserMayChooseModel":"Instance","AvatarImportService.ImportFBXAnimationUserMayChooseModel":"Instance","AvatarImportService.ImportFbxRigWithoutSceneLoad":"Instance","AvatarImportService.ImportLoadedFBXAnimation":"Instance","AvatarImportService.LoadRigAndDetectType":"Instance","BaseImportData.GetPreview":"Instance","BaseWrap.GetCageOffset":"Vector3","BodyPosition.GetLastForce":"Vector3","BodyPosition.lastForce":"Vector3","BodyVelocity.GetLastForce":"Vector3","BodyVelocity.lastForce":"Vector3","CaptureService.ApplySnapshotEnvironment":"Instance","CaptureService.GetCaptureSizeAsync":"Vector2","DragDetector.AddConstraintFunction":"RBXScriptConnection","DragDetector.GetReferenceFrame":"CFrame","CollectionService.GetInstanceAddedSignal":"RBXScriptSignal","CollectionService.GetInstanceRemovedSignal":"RBXScriptSignal","CollectionService.GetTagAddedSignal":"RBXScriptSignal","CollectionService.GetTagRemovedSignal":"RBXScriptSignal","Constraint.GetDebugAppliedForce":"Vector3","Constraint.GetDebugAppliedTorque":"Vector3","ContentProvider.GetAssetFetchStatusChangedSignal":"RBXScriptSignal","ContextActionService.GetButton":"Instance","DataStoreService.GetDataStore":"DataStore","DataStoreService.GetGlobalDataStore":"DataStore","DataStoreService.GetOrderedDataStore":"OrderedDataStore","DataStoreService.ListDataStoresAsync":"DataStoreListingPages","DebuggerConnection.GetFrameById":"StackFrame","DebuggerConnection.GetThreadById":"ThreadState","DebuggerConnection.GetVariableById":"DebuggerVariable","DebuggerConnectionManager.GetAvailableConnection":"DebuggerConnection","DebuggerConnectionManager.GetConnectionById":"DebuggerConnection","DebuggerManager.AddDebugger":"Instance","DebuggerVariable.GetVariableByIndex":"DebuggerVariable","DebuggerVariable.GetVariableByName":"DebuggerVariable","EulerRotationCurve.GetRotationAtTime":"CFrame","EulerRotationCurve.X":"FloatCurve","EulerRotationCurve.Y":"FloatCurve","EulerRotationCurve.Z":"FloatCurve","FaceAnimatorService.GetTrackerLodController":"TrackerLodController","FaceControls.GetStaticFacialPose":"FaceControls","FacialAnimationStreamingServiceV2.GetStats":"FacialAnimationStreamingServiceStats","FloatCurve.GetKeyAtIndex":"FloatCurveKey","GamepadService.GetGamepadCursorPosition":"Vector2","GeometryService.CreateBasicMeshPart":"MeshPart","GeometryService.BakeToMeshAsync":"MeshPart","GeometryService.SweepPartAsync":"MeshPart","GlobalDataStore.OnUpdate":"RBXScriptConnection","DataStore.ListKeysAsync":"DataStoreKeyPages","DataStore.ListVersionsAsync":"DataStoreVersionPages","OrderedDataStore.GetSortedAsync":"DataStorePages","GroupService.GetAlliesAsync":"StandardPages","GroupService.GetEnemiesAsync":"StandardPages","ScrollingFrame.GetSampledInertialVelocity":"Vector2","ScrollingFrame.GetScrollVelocity":"Vector2","PluginGui.GetRelativeMousePosition":"Vector2","GuiService.GetClosestDialogToPosition":"Instance","GuiService.GetClosestVisibleDialogToPosition":"Dialog","GuiService.GetHardwareSafeViewport":"Vector2","GuiService.GetInsetArea":"Rect","GuiService.GetScreenResolution":"Vector2","HttpService.RequestInternal":"Instance","Humanoid.GetAccessoryHandleScale":"Vector3","Humanoid.GetAppliedDescription":"HumanoidDescription","Humanoid.GetMoveVelocity":"Vector3","Humanoid.GetRelativeVelocityAtFloor":"Vector3","Humanoid.LoadAnimation":"AnimationTrack","Humanoid.loadAnimation":"AnimationTrack","IKControl.GetNodeLocalCFrame":"CFrame","IKControl.GetNodeWorldCFrame":"CFrame","IKControl.GetRawFinalTarget":"CFrame","IKControl.GetSmoothedFinalTarget":"CFrame","AssetImportSession.GetImportTree":"Instance","AssetImportSession.GetPlaceholderInstanceTree":"Instance","AssetImportSession.GetRigVisualization":"Instance","InsertService.LoadLocalAsset":"Instance","InsertService.CreateMeshPartAsync":"MeshPart","InsertService.LoadAsset":"Instance","InsertService.LoadAssetVersion":"Instance","InsertService.LoadAssetWithBytecodeAsync":"Instance","InsertService.loadAsset":"Instance","KeyframeSequenceProvider.GetKeyframeSequence":"Instance","KeyframeSequenceProvider.GetKeyframeSequenceById":"Instance","KeyframeSequenceProvider.GetAnimations":"Instance","KeyframeSequenceProvider.GetAnimationsAsync":"Instance","KeyframeSequenceProvider.GetKeyframeSequenceAsync":"Instance","Lighting.GetMoonDirection":"Vector3","Lighting.GetSunDirection":"Vector3","LocalizationService.GetTranslatorForPlayer":"Instance","LocalizationService.GetTranslatorForLocaleAsync":"Instance","LocalizationService.GetTranslatorForPlayerAsync":"Instance","LocalizationService.PromptUploadCSVToGameTable":"Instance","LocalizationTable.GetTranslator":"Instance","MarketplaceService.BindReceiptHandler":"RBXScriptConnection","MarketplaceService.GetDeveloperProductsAsync":"Instance","MaterialService.GetMaterialOverrideChanged":"RBXScriptSignal","MaterialService.GetMaterialVariant":"MaterialVariant","MemStorageService.Bind":"MemStorageConnection","MemStorageService.BindAndFire":"MemStorageConnection","MemoryStoreService.GetHashMap":"MemoryStoreHashMap","MemoryStoreService.GetQueue":"MemoryStoreQueue","MemoryStoreService.GetSortedMap":"MemoryStoreSortedMap","MessageBusService.Subscribe":"Instance","MessageBusService.SubscribeToProtocolMethodRequest":"Instance","MessageBusService.SubscribeToProtocolMethodResponse":"Instance","MessagingService.SubscribeAsync":"RBXScriptConnection","MetaBreakpointManager.AddBreakpoint":"Instance","MetaBreakpointManager.GetBreakpointById":"MetaBreakpoint","NetworkReplicator.GetPlayer":"Instance","OmniRecommendationsService.MakeRequest":"HttpRequest","OpenCloudService.GetApiV1":"OpenCloudApiV1","PVInstance.GetPivot":"CFrame","BasePart.AngularAccelerationToTorque":"Vector3","BasePart.BindToCollisionSummaries":"RBXScriptConnection","BasePart.GetClosestPointOnSurface":"Vector3","BasePart.GetNetworkOwner":"Instance","BasePart.GetRenderCFrame":"CFrame","BasePart.GetRootPart":"Instance","BasePart.GetVelocityAtPosition":"Vector3","BasePart.TorqueToAngularAcceleration":"Vector3","BasePart.IntersectAsync":"Instance","BasePart.SubtractAsync":"Instance","BasePart.UnionAsync":"Instance","Terrain.CellCenterToWorld":"Vector3","Terrain.CellCornerToWorld":"Vector3","Terrain.CopyRegion":"TerrainRegion","Terrain.GetMaterialColor":"Color3","Terrain.WorldToCell":"Vector3","Terrain.WorldToCellPreferEmpty":"Vector3","Terrain.WorldToCellPreferSolid":"Vector3","Camera.GetRenderCFrame":"CFrame","Camera.ScreenPointToRay":"Ray","Camera.ViewportPointToRay":"Ray","Model.GetExtentsSize":"Vector3","Model.GetModelCFrame":"CFrame","Model.GetModelSize":"Vector3","Model.GetPrimaryPartCFrame":"CFrame","Actor.BindToMessage":"RBXScriptConnection","Actor.BindToMessageParallel":"RBXScriptConnection","PackageService.UpdateAsync":"Instance","PackageUIService.ConvertToPackageAsync":"Instance","PackageUIService.SetPackageVersion":"Instance","PathfindingService.CreatePath":"Path","PathfindingService.ComputeRawPathAsync":"Path","PathfindingService.ComputeSmoothPathAsync":"Path","PathfindingService.FindPathAsync":"Path","Player.GetMouse":"Mouse","Player.GetSeatRequested":"Instance","Player.GetToolRequested":"Instance","Player.LoadInstance":"Instance","Player.loadInstance":"Instance","Players.CreateLocalPlayer":"Player","Players.CreateThumbnailPlayer":"Player","Players.GetPlayerByUserId":"Player","Players.GetPlayerFromCharacter":"Player","Players.playerFromCharacter":"Player","Players.CreateHumanoidModelFromDescription":"Model","Players.CreateHumanoidModelFromDescriptionAsync":"Model","Players.CreateHumanoidModelFromUserId":"Model","Players.CreateHumanoidModelFromUserIdAsync":"Model","Players.GetCharacterAppearanceAsync":"Model","Players.GetFriendsAsync":"FriendPages","Players.GetHumanoidDescriptionFromOutfitId":"HumanoidDescription","Players.GetHumanoidDescriptionFromOutfitIdAsync":"HumanoidDescription","Players.GetHumanoidDescriptionFromUserId":"HumanoidDescription","Players.GetHumanoidDescriptionFromUserIdAsync":"HumanoidDescription","Plugin.CreatePluginAction":"PluginAction","Plugin.CreatePluginMenu":"PluginMenu","Plugin.CreateToolbar":"PluginToolbar","Plugin.GetMouse":"PluginMouse","Plugin.Intersect":"Instance","Plugin.OnInvoke":"Instance","Plugin.OnInvokeSuspendOverride":"Instance","Plugin.OnSetItem":"Instance","Plugin.Union":"Instance","Plugin.CreateDockWidgetPluginGui":"DockWidgetPluginGui","Plugin.CreateDockWidgetPluginGuiAsync":"DockWidgetPluginGui","Plugin.CreateQWidgetPluginGui":"QWidgetPluginGui","Plugin.ImportFbxAnimation":"Instance","Plugin.ImportFbxAnimationAsync":"Instance","Plugin.ImportFbxRig":"Instance","Plugin.ImportFbxRigAsync":"Instance","PluginManager.CreatePlugin":"Instance","PluginManagerInterface.CreatePlugin":"Instance","PluginMenu.AddNewAction":"Instance","PluginMenu.ShowAsync":"Instance","PluginToolbar.CreateButton":"PluginToolbarButton","PluginToolbar.CreatePopupButton":"PluginToolbarButton","RunService.BindToAnimation":"RBXScriptConnection","RunService.BindToAnimationParallel":"RBXScriptConnection","RunService.BindToSimulation":"RBXScriptConnection","RunService.BindToSimulationParallel":"RBXScriptConnection","ScriptDebugger.AddWatch":"Instance","ScriptDebugger.SetBreakpoint":"Instance","ScriptDocument.GetScript":"LuaSourceContainer","ScriptEditorService.FindScriptDocument":"ScriptDocument","ScriptEditorService.GetActiveScriptDocument":"ScriptDocument","ScriptRegistrationService.GetSourceContainerByScriptGuid":"LuaSourceContainer","ScriptService.ResolveModulePath":"Instance","Selection.AddFocusCallback":"RBXScriptConnection","ServiceProvider.FindService":"Instance","ServiceProvider.GetService":"Instance","ServiceProvider.getService":"Instance","ServiceProvider.service":"Instance","SharedTableRegistry.GetSharedTable":"SharedTable","Sound.GetUnderlyingAudioPlayer":"AudioPlayer","StudioAssetService.AutoSetupAvatarAsync":"Instance","StudioAssetService.AutoSetupSerializedAvatarAsync":"Instance","StudioAssetService.RequestAvatarAutosetupAsync":"Instance","StudioAssetService.UploadAndInsertAssetForJobAsync":"Instance","StudioPublishService.RegisterPublishHold":"RBXScriptConnection","StudioSdkService.GetSdk":"Instance","StudioService.PromptImportFile":"Instance","StudioService.PromptImportFileAsync":"Instance","StudioTheme.GetColor":"Color3","TeleportService.GetArrivingTeleportGui":"Instance","TeleportService.TeleportAsync":"Instance","TerrainRegion.ApplyTransformSubregion":"TerrainRegion","TextChannel.DisplaySystemMessage":"TextChatMessage","TextChannel.SendAsync":"TextChatMessage","TextChannel.SendDictatedSpeechAsync":"TextChatMessage","TextChannel.SendInternalAsync":"TextChatMessage","TextChannel.SendPresetAsync":"TextChatMessage","TextChatService.SendDictatedSpeechUniverseChatAsync":"TextChatMessage","TextChatService.SendUniverseChatMessageAsync":"TextChatMessage","TextChatService.SendUniverseChatPresetAsync":"TextChatMessage","TextFilterTranslatedResult.GetTranslationForLocale":"TextFilterResult","TextService.GetTextSize":"Vector2","TextService.FilterAndTranslateStringAsync":"TextFilterTranslatedResult","TextService.FilterStringAsync":"TextFilterResult","TextService.GetTextBoundsAsync":"Vector2","ThreadState.GetFrame":"Instance","TweenService.Create":"Tween","UGCValidationService.GetEditableImageSize":"Vector2","UGCValidationService.GetExpectedTposeRotation":"CFrame","UGCValidationService.GetLayeredClothingPostDeformationSize":"Vector3","UGCValidationService.GetLayeredClothingPostDeformationSizeAsync":"Vector3","UGCValidationService.GetMeshDataBinaryString":"BinaryStringValue","UserInputService.GetDeviceAcceleration":"InputObject","UserInputService.GetDeviceGravity":"InputObject","UserInputService.GetFocusedTextBox":"TextBox","UserInputService.GetMouseDelta":"Vector2","UserInputService.GetMouseLocation":"Vector2","UserInputService.GetUserCFrame":"CFrame","VRService.GetUserCFrame":"CFrame","Vector3Curve.X":"FloatCurve","Vector3Curve.Y":"FloatCurve","Vector3Curve.Z":"FloatCurve"}};
Object.assign(builtinClassParents, apiMemberTypes.parents);

const executorMemberPropertyTypes = Object.create(null);
const executorMemberReturnTypes = Object.create(null);
const executorGlobalFunctions = [
    ['identifyexecutor', 'identifyexecutor()', 'Returns the executor name and version.', '`name: string, version: string`'],
    ['getexecutorname', 'getexecutorname()', 'Returns the executor name.', '`string`'],
    ['getexecutorversion', 'getexecutorversion()', 'Returns the executor version string.', '`string`'],
    ['getgenv', 'getgenv()', 'Returns the shared executor environment table, where values written by one script can be read by another.', '`table`'],
    ['getrenv', 'getrenv()', 'Returns the protected game environment table.', '`table`'],
    ['request', 'request(options)', 'Performs an HTTP request and yields until a response arrives. `options` accepts `Url`/`url`, optional `Method`/`method` (default `"GET"`), `Body`/`body`, `Headers`/`headers`, and `Cookies`/`cookies`. A `Fingerprint` header containing the executor HWID is added when missing. Requests to vulnerable Roblox API endpoints are blocked.', '`{ Success: boolean, Body: string, StatusCode: number, StatusMessage: string, Headers: table }`'],
    ['httprequest', 'httprequest(options)', 'Alias of `request(options)`. Performs an HTTP request and returns the response table.', '`{ Success: boolean, Body: string, StatusCode: number, StatusMessage: string, Headers: table }`'],
    ['http_request', 'http_request(options)', 'Alias of `request(options)`. Performs an HTTP request and returns the response table.', '`{ Success: boolean, Body: string, StatusCode: number, StatusMessage: string, Headers: table }`'],
    ['isrbxactive', 'isrbxactive()', 'Returns `true` while the Roblox window is focused.', '`boolean`'],
    ['isgameactive', 'isgameactive()', 'Alias of `isrbxactive()`. Returns `true` while the Roblox window is focused.', '`boolean`'],
    ['iswindowactive', 'iswindowactive()', 'Alias of `isrbxactive()`. Returns `true` while the Roblox window is focused.', '`boolean`'],
    ['gethwid', 'gethwid()', 'Returns the cached executor hardware identifier.', '`string`'],
    ['HttpGet', 'HttpGet(url, nocache)', 'Downloads the text at `url` and caches the result. Pass `nocache = true` to bypass the cache. Also available as `game:HttpGet`.', '`string`'],
    ['HttpGetAsync', 'HttpGetAsync(url, nocache)', 'Alias of `HttpGet(url, nocache)`. Downloads the text at `url`. Also available as `game:HttpGetAsync`.', '`string`'],
    ['httpget', 'httpget(url, nocache)', 'Alias of `HttpGet(url, nocache)`. Downloads the text at `url`. Also available as `game:httpget`.', '`string`'],
    ['http_get', 'http_get(url, nocache)', 'Alias of `HttpGet(url, nocache)`. Downloads the text at `url`. Also available as `game:http_get`.', '`string`'],
    ['setclipboard', 'setclipboard(text)', 'Replaces the clipboard contents with `text`.'],
    ['toclipboard', 'toclipboard(text)', 'Alias of `setclipboard(text)`. Replaces the clipboard contents with `text`.'],
    ['setrbxclipboard', 'setrbxclipboard(text)', 'Alias of `setclipboard(text)`. Replaces the clipboard contents with `text`.'],
    ['getclipboard', 'getclipboard()', 'Returns the current clipboard text.', '`string`'],
    ['getscriptbytecode', 'getscriptbytecode(target)', 'Returns the raw compiled bytecode for a script instance, or `nil` when it is unavailable.', '`string?`'],
    ['dumpstring', 'dumpstring(target)', 'Alias of `getscriptbytecode(target)`. Returns raw compiled bytecode or `nil`.', '`string?`'],
    ['getscripthash', 'getscripthash(target)', 'Returns the SHA-384 hex digest of the script bytecode, or `nil` when bytecode is unavailable.', '`string?`'],
    ['decompile', 'decompile(script)', 'Requests a decompilation of the script bytecode from `api.lua.expert` and returns the source, or `nil` on failure.', '`string?`'],
    ['messagebox', 'messagebox(text, caption, kind)', 'Shows a native message box and yields until the user responds. `kind` selects the icon: `1` Error, `2` Question, `3` Warning, `4` Information.', '`number`'],
    ['queue_on_teleport', 'queue_on_teleport(source)', 'Queues `source` to run automatically after the next teleport.'],
    ['queueonteleport', 'queueonteleport(source)', 'Alias of `queue_on_teleport(source)`. Queues a script to run after the next teleport.'],
    ['clear_queue_on_teleport', 'clear_queue_on_teleport()', 'Clears all scripts queued for execution after teleport.'],
    ['clearqueueonteleport', 'clearqueueonteleport()', 'Alias of `clear_queue_on_teleport()`. Clears the teleport queue.'],
    ['clearteleportqueue', 'clearteleportqueue()', 'Alias of `clear_queue_on_teleport()`. Clears the teleport queue.'],
    ['clear_teleport_queue', 'clear_teleport_queue()', 'Alias of `clear_queue_on_teleport()`. Clears the teleport queue.'],
    ['readfile', 'readfile(path)', 'Reads a file from the workspace folder and returns its contents.', '`string`'],
    ['writefile', 'writefile(path, data)', 'Writes `data` to a file in the workspace folder. Unsafe paths and blocked file extensions are rejected.'],
    ['appendfile', 'appendfile(path, data)', 'Appends `data` to a file in the workspace folder. Unsafe paths and blocked file extensions are rejected.'],
    ['isfile', 'isfile(path)', 'Returns `true` if `path` is an existing file.', '`boolean`'],
    ['isfolder', 'isfolder(path)', 'Returns `true` if `path` is an existing folder.', '`boolean`'],
    ['makefolder', 'makefolder(path)', 'Creates a folder in the workspace directory.'],
    ['delfile', 'delfile(path)', 'Deletes a file from the workspace directory.'],
    ['delfolder', 'delfolder(path)', 'Deletes a folder from the workspace directory.'],
    ['listfiles', 'listfiles(path, recursive)', 'Returns a table of file and folder paths inside `path`. Pass `recursive = true` to include nested entries.', '`string[]`'],
    ['getcustomasset', 'getcustomasset(path)', 'Copies a workspace file into the executor asset folder and returns its `rbxasset://betterincognito/` URI.', '`string`'],
    ['loadfile', 'loadfile(path)', 'Reads and compiles a Lua file without executing it.', '`function?, string?`'],
    ['dofile', 'dofile(path)', 'Reads, compiles, and executes a Lua file, returning the chunk results.'],
    ['renamefile', 'renamefile(oldpath, newpath)', 'Renames a file in the workspace directory.'],
    ['movefile', 'movefile(oldpath, newpath)', 'Moves or replaces a file in the workspace directory.'],
    ['loadstring', 'loadstring(source, chunkname)', 'Compiles `source` into a callable chunk using the executor loader.', '`function?, string?`'],
    ['iscclosure', 'iscclosure(fn)', 'Returns `true` if `fn` is a C closure.', '`boolean`'],
    ['islclosure', 'islclosure(fn)', 'Returns `true` if `fn` is a Lua closure.', '`boolean`'],
    ['require', 'require(target)', 'Requires a ModuleScript through the executor protected module loader.'],
    ['getinstances', 'getinstances()', 'Returns a table containing every instance in the game, including unparented instances.', '`Instance[]`'],
    ['getnilinstances', 'getnilinstances()', 'Returns a table of unparented instances whose `Parent` is `nil`.', '`Instance[]`'],
    ['getscripts', 'getscripts(includeCore)', 'Returns a table of scripts in the game. Pass `true` to include scripts under `CoreGui` and `CorePackages`.', '`Instance[]`'],
    ['getmodules', 'getmodules(includeCore)', 'Returns a table of `ModuleScript` instances. Pass `true` to include core modules.', '`Instance[]`'],
    ['getloadedmodules', 'getloadedmodules(includeCore)', 'Returns a table of `ModuleScript` instances that are currently loaded. Pass `true` to include core modules.', '`Instance[]`'],
    ['getrunningscripts', 'getrunningscripts(includeCore)', 'Returns a table of scripts that are currently running. Pass `true` to include core scripts.', '`Instance[]`'],
    ['gethui', 'gethui()', 'Returns the executor hidden GUI parent folder under `CoreGui`.', '`Instance`'],
    ['get_hidden_gui', 'get_hidden_gui()', 'Alias of `gethui()`. Returns the executor hidden GUI parent folder.', '`Instance`'],
    ['Stats', 'Stats()', 'Returns the protected `Stats` service proxy.', '`Instance`'],
    ['stats', 'stats()', 'Returns the protected `Stats` service proxy.', '`Instance`'],
    ['settings', 'settings()', 'Returns the protected `UserSettings` service proxy.', '`Instance`'],
    ['UserSettings', 'UserSettings()', 'Returns the protected `UserSettings` service proxy.', '`Instance`'],
    ['isrenderobj', 'isrenderobj(obj)', 'Returns `true` when `obj` is a live `Drawing` object.', '`boolean`'],
    ['cleardrawcache', 'cleardrawcache()', 'Removes every active `Drawing` object.'],
    ['getrenderproperty', 'getrenderproperty(obj, prop)', 'Returns a property value from a `Drawing` object.'],
    ['setrenderproperty', 'setrenderproperty(obj, prop, value)', 'Sets a property on a `Drawing` object.'],
    ['base64encode', 'base64encode(data)', 'Encodes `data` as a standard base64 string.', '`string`'],
    ['base64_encode', 'base64_encode(data)', 'Alias of `base64encode(data)`. Encodes `data` as a standard base64 string.', '`string`'],
    ['base64decode', 'base64decode(data)', 'Decodes a base64 string back into raw bytes.', '`string`'],
    ['base64_decode', 'base64_decode(data)', 'Alias of `base64decode(data)`. Decodes a base64 string back into raw bytes.', '`string`'],
    ['lz4compress', 'lz4compress(data)', 'Compresses `data` with LZ4. Input is limited to 10 MiB.', '`string`'],
    ['lz4decompress', 'lz4decompress(data, size)', 'Decompresses LZ4 data and validates the result length. `size` is the expected uncompressed size in bytes (maximum 10 MiB).', '`string`'],
    ['cryptencrypt', 'cryptencrypt(key, vector, mode, padding, data)', 'Legacy AES helper: encrypts base64 `data` and returns base64 ciphertext plus the base64 IV when the mode uses one.', '`string, string?`'],
    ['cryptdecrypt', 'cryptdecrypt(key, vector, mode, padding, data)', 'Legacy AES helper: decrypts base64 `data` and returns the raw plaintext.', '`string`'],
    ['rconsolecreate', 'rconsolecreate()', 'Creates the executor console window.'],
    ['rconsoledestroy', 'rconsoledestroy()', 'Destroys the executor console window.'],
    ['rconsoleshow', 'rconsoleshow()', 'Shows the executor console window.'],
    ['rconsolehide', 'rconsolehide()', 'Hides the executor console window.'],
    ['rconsolehidden', 'rconsolehidden()', 'Returns `true` if the executor console is hidden.', '`boolean`'],
    ['rconsoleprint', 'rconsoleprint(text)', 'Writes `text` to the executor console.'],
    ['rconsoleinfo', 'rconsoleinfo(text)', 'Writes `text` to the executor console as an info message.'],
    ['rconsolewarn', 'rconsolewarn(text)', 'Writes `text` to the executor console as a warning.'],
    ['rconsoleerr', 'rconsoleerr(text)', 'Writes `text` to the executor console as an error.'],
    ['rconsolesettitle', 'rconsolesettitle(title)', 'Sets the executor console window title.'],
    ['rconsolename', 'rconsolename(title)', 'Alias of `rconsolesettitle(title)`. Sets the console window title.'],
    ['rconsoleclear', 'rconsoleclear()', 'Clears the executor console output.'],
    ['rconsoleinput', 'rconsoleinput()', 'Waits for and returns a line of input from the executor console, yielding until input is submitted.', '`string`'],
    ['consoleinput', 'consoleinput()', 'Alias of `rconsoleinput()`. Waits for and returns console input.', '`string`'],
    ['consolecreate', 'consolecreate()', 'Alias of `rconsolecreate()`. Creates the executor console.'],
    ['consoledestroy', 'consoledestroy()', 'Alias of `rconsoledestroy()`. Destroys the executor console.'],
    ['consoleshow', 'consoleshow()', 'Alias of `rconsoleshow()`. Shows the executor console.'],
    ['consolehide', 'consolehide()', 'Alias of `rconsolehide()`. Hides the executor console.'],
    ['consolehidden', 'consolehidden()', 'Alias of `rconsolehidden()`. Returns `true` if the console is hidden.', '`boolean`'],
    ['consoleprint', 'consoleprint(text)', 'Alias of `rconsoleprint(text)`. Writes text to the executor console.'],
    ['consoleinfo', 'consoleinfo(text)', 'Alias of `rconsoleinfo(text)`. Writes an info message to the console.'],
    ['consolewarn', 'consolewarn(text)', 'Alias of `rconsolewarn(text)`. Writes a warning to the console.'],
    ['consoleerr', 'consoleerr(text)', 'Alias of `rconsoleerr(text)`. Writes an error to the console.'],
    ['rconsoleerror', 'rconsoleerror(text)', 'Alias of `rconsoleerr(text)`. Writes `text` to the executor console as an error.'],
    ['consoleerror', 'consoleerror(text)', 'Alias of `rconsoleerr(text)`. Writes `text` to the executor console as an error.'],
    ['consolesettitle', 'consolesettitle(title)', 'Alias of `rconsolesettitle(title)`. Sets the console window title.'],
    ['consoleclear', 'consoleclear()', 'Alias of `rconsoleclear()`. Clears the console output.'],
    ['fireclickdetector', 'fireclickdetector(clickdetector, distance, eventName)', 'Fires a `ClickDetector` event. `distance` defaults to `0`, `eventName` defaults to `"MouseClick"`, and valid events are `MouseClick`, `RightMouseClick`, `MouseHoverEnter`, and `MouseHoverLeave`.'],
    ['fire_click_detector', 'fire_click_detector(clickdetector, distance, eventName)', 'Alias of `fireclickdetector(...)`. Fires a `ClickDetector` event.'],
    ['fireproximityprompt', 'fireproximityprompt(prompt)', 'Triggers a `ProximityPrompt` natively for the local player.'],
    ['firetouchinterest', 'firetouchinterest(part1, part2, toggle)', 'Fires or ends a touch between two `BasePart` instances natively. Pass `false`/`0` for `Touched` or `true`/`1` for `TouchEnded`.'],
    ['compareinstances', 'compareinstances(instance1, instance2)', 'Returns `true` when both arguments reference the same `Instance`.', '`boolean`'],
    ['getgc', 'getgc(includetables)', 'Returns a table of all objects currently tracked by the garbage collector. Pass `true` for `includetables` to also include tables; the returned table holds weak values.', '`table`'],
    ['getconstant', 'getconstant(fn, index)', 'Returns the constant at `index` from a Lua function\'s prototype or a `ProtoProxy`.', '`any`'],
    ['getconstants', 'getconstants(fn)', 'Returns a table containing the constants used by a Lua function\'s prototype or a `ProtoProxy`.', '`table`'],
    ['setconstant', 'setconstant(fn, index, value)', 'Replaces the constant at `index` in a Lua function\'s prototype or a `ProtoProxy`.', '`boolean`'],
    ['getupvalue', 'getupvalue(fn, index)', 'Returns the value of the upvalue at `index` from a Lua function. Returns `nil` for an inactive `ProtoProxy`.', '`any?`'],
    ['getupvalues', 'getupvalues(fn)', 'Returns a table of upvalue values for a Lua function. Returns an empty table for an inactive `ProtoProxy`.', '`table`'],
    ['setupvalue', 'setupvalue(fn, index, value)', 'Sets the upvalue at `index` on a Lua function to `value`.'],
    ['getstack', 'getstack(level, index)', 'Returns a snapshot of the stack values at `level`, or the single value at `index`. Accepts `(thread, level, index)` to inspect another thread.', '`any`'],
    ['setstack', 'setstack(level, index, value)', 'Sets the stack value at `index` for `level` to `value`. Accepts `(thread, level, index, value)` to modify another thread.', '`boolean`'],
    ['getproto', 'getproto(fn, index, activated)', 'Returns the nested prototype at `index` as a `ProtoProxy`. When `activated` is `true`, returns a table of activated functions captured up the prototype chain.', '`ProtoProxy | table`'],
    ['getprotos', 'getprotos(fn)', 'Returns a table of nested `ProtoProxy` objects defined by a Lua function.', '`table`'],
    ['getinfo', 'getinfo(target, options)', 'Returns a table describing a function, `ProtoProxy`, or stack level. `options` is a string of flags from `sSlnuaf` and defaults to `"slnuaf"`.', '`table?`']
];

function addGlobalName(name, kind, detail, doc, merge) {
    if (!name) return;
    let normalizedKind = kind || 'variable';
    if (builtinModuleNames.has(name)) normalizedKind = 'module';
    else if (builtinVariableNames.has(name)) normalizedKind = 'variable';
    const existing = autocompleteGlobals.get(name);
    if (!existing) {
        autocompleteGlobals.set(name, { kind: normalizedKind, detail: detail || name, doc: doc || '' });
        return;
    }
    if (!merge) return;
    if (kind) existing.kind = normalizedKind;
    if (detail) existing.detail = detail;
    if (doc) existing.doc = doc;
}

function addMemberName(typeName, member, callable, detail, doc) {
    if (!typeName || !member) return;
    let set = autocompleteSet.get(typeName);
    if (!set) {
        set = new Set();
        autocompleteSet.set(typeName, set);
        autocompleteData[typeName] = [];
    }
    if (!set.has(member)) {
        set.add(member);
        autocompleteData[typeName].push(member);
    }
    const key = typeName + '.' + member;
    const existing = autocompleteMeta[key];
    if (!existing) {
        autocompleteMeta[key] = { callable: Boolean(callable), detail: detail || typeName, doc: doc || '' };
        return;
    }
    if (callable) existing.callable = true;
    if (detail && detail !== typeName) existing.detail = detail;
    if (doc && (!existing.doc || doc.length > existing.doc.length)) existing.doc = doc;
}

function mergeMemberSet(target, source) {
    const members = autocompleteData[source] || [];
    for (const member of members) {
        const meta = autocompleteMeta[source + '.' + member];
        addMemberName(target, member, meta && meta.callable, meta ? meta.detail : source, meta ? meta.doc : '');
    }
}

function inheritClassMembers(name, stack) {
    const parent = builtinClassParents[name];
    if (!parent) return;
    const active = stack || new Set();
    if (active.has(name)) return;
    active.add(name);
    inheritClassMembers(parent, active);
    if (autocompleteSet.has(parent)) mergeMemberSet(name, parent);
    active.delete(name);
}

function cleanDocumentation(value) {
    return String(value || '')
        .replace(/<[^>]*>/g, ' ')
        .replace(/&nbsp;/g, ' ')
        .replace(/&lt;/g, '<')
        .replace(/&gt;/g, '>')
        .replace(/&amp;/g, '&')
        .replace(/\s+/g, ' ')
        .trim();
}

function apiDocumentation(apiData, reference) {
    if (!reference) return '';
    const entry = typeof reference === 'string' ? apiData[reference] : null;
    return entry ? cleanDocumentation(entry.documentation) : '';
}

function isSignalEntry(entry) {
    if (!entry || typeof entry !== 'object' || !entry.keys || typeof entry.keys !== 'object') return false;
    return Boolean(entry.keys.Connect || entry.keys.Wait || entry.keys.Once);
}

function describeEntry(typeName, memberName, entry, apiData, options) {
    if (!entry || typeof entry !== 'object') return null;
    const opts = options || {};
    const overloads = entry.overloads && typeof entry.overloads === 'object' ? Object.keys(entry.overloads) : [];
    const params = Array.isArray(entry.params) ? entry.params : [];
    const returns = Array.isArray(entry.returns) ? entry.returns : [];
    const callable = overloads.length > 0 || params.length > 0 || returns.length > 0;
    const signal = !callable && isSignalEntry(entry);
    const isGlobal = Boolean(opts.global);
    const owner = opts.owner || typeName || '';
    const separator = opts.separator || '.';
    let paramText = '';
    if (overloads.length) {
        paramText = overloads.length === 1 ? overloads[0].split(' -> ')[0] : '(...)';
    } else if (callable) {
        const names = params.map(param => param && param.name).filter(Boolean);
        const shown = (!isGlobal && names[0] === 'self') ? names.slice(1) : names;
        paramText = '(' + shown.map(name => name === 'params' ? '...' : name).join(', ') + ')';
    }
    const callSignature = callable ? memberName + paramText : memberName;
    const fullSignature = callable
        ? (owner && !isGlobal ? owner + separator + callSignature : callSignature)
        : (owner && !isGlobal ? owner + '.' + memberName : memberName);
    const detail = callable ? callSignature : signal ? 'RBXScriptSignal' : 'property';
    const lines = ['```lua', fullSignature, '```'];
    if (signal) lines.push('', 'RBXScriptSignal event');
    const description = cleanDocumentation(entry.documentation);
    if (description) lines.push('', description);
    const paramLines = [];
    for (const param of params) {
        if (!param || !param.name || param.name === 'self') continue;
        const pdoc = apiDocumentation(apiData, param.documentation);
        if (pdoc) paramLines.push('- `' + param.name + '`: ' + pdoc);
    }
    if (paramLines.length) lines.push('', '**Parameters**', '', ...paramLines);
    const returnLines = returns.map(reference => apiDocumentation(apiData, reference)).filter(Boolean);
    if (returnLines.length) lines.push('', '**Returns**', '', ...returnLines.map(text => '- ' + text));
    if (overloads.length) {
        lines.push('', '**Overloads**', '');
        for (const overload of overloads) lines.push('- `' + memberName + overload + '`');
    }
    if (entry.learn_more_link) lines.push('', '[Documentation](' + entry.learn_more_link + ')');
    return { callable: callable, detail: detail, doc: lines.join('\n') };
}

function describeGlobalDoc(name, entry) {
    const lines = ['```lua', name, '```'];
    const description = cleanDocumentation(entry.documentation);
    if (description) lines.push('', description);
    if (entry.learn_more_link) lines.push('', '[Documentation](' + entry.learn_more_link + ')');
    return lines.join('\n');
}

function addServiceName(name, doc, link) {
    if (!name) return;
    const existing = autocompleteServices.get(name);
    if (!existing) {
        autocompleteServices.set(name, { doc: doc || '', link: link || '' });
        return;
    }
    if (doc && doc.length > (existing.doc || '').length) existing.doc = doc;
    if (link) existing.link = link;
}

function serviceDocumentation(name, info) {
    const lines = ['```lua', 'game:GetService("' + name + '")', '```'];
    if (info && info.doc) lines.push('', info.doc);
    if (info && info.link) lines.push('', '[Documentation](' + info.link + ')');
    return lines.join('\n');
}

function classDocumentation(name, codeSample) {
    const info = autocompleteClassDocs[name];
    const lines = ['```lua', codeSample || name, '```'];
    if (info && info.doc) lines.push('', info.doc);
    if (info && info.link) lines.push('', '[Documentation](' + info.link + ')');
    return lines.join('\n');
}

function addDataModelServiceMembers() {
    for (const name of dataModelServiceMembers) {
        addMemberName('DataModel', name, false, 'service', serviceDocumentation(name, autocompleteServices.get(name)));
    }
}

function builtinGlobalClassDoc(name, sourceClass, sample, summary) {
    const info = autocompleteClassDocs[sourceClass];
    const lines = ['```lua', sample || name, '```'];
    if (summary) lines.push('', summary);
    if (info && info.doc) lines.push('', info.doc);
    if (info && info.link) lines.push('', '[Documentation](' + info.link + ')');
    return lines.join('\n');
}

function applyBuiltinGlobalDocs() {
    addGlobalName('game', 'variable', 'DataModel',
        builtinGlobalClassDoc('game', 'DataModel', 'game', "Global reference to the game's `DataModel`, the root of Roblox's instance hierarchy and parent of all services."), true);
    addGlobalName('workspace', 'variable', 'Workspace',
        builtinGlobalClassDoc('workspace', 'Workspace', 'workspace', 'Global reference to the `Workspace` service, which contains all 3D objects in the game.'), true);
    addGlobalName('script', 'variable', 'Script',
        builtinGlobalClassDoc('script', 'Script', 'script', 'Reference to the running `Script` instance (such as a `Script`, `LocalScript`, or `ModuleScript`).'), true);
    addGlobalName('plugin', 'variable', 'Plugin',
        builtinGlobalClassDoc('plugin', 'Plugin', 'plugin', 'Reference to the `Plugin` instance when this code is running in a plugin context.'), true);
    addGlobalName('shared', 'variable', 'table', ['```lua', 'shared', '```', '', 'Global table shared between scripts in the same context.'].join('\n'), true);
    addGlobalName('_G', 'variable', 'table', ['```lua', '_G', '```', '', 'Global environment table for the current Lua state.'].join('\n'), true);
    addGlobalName('_VERSION', 'variable', 'string', ['```lua', '_VERSION', '```', '', 'String containing the current Lua version.'].join('\n'), true);
    addGlobalName('Enum', 'module', 'Enum', ['```lua', 'Enum', '```', '', 'Global table containing Roblox enums, for example `Enum.KeyCode.E`.'].join('\n'), true);
}

function addApiMembers(typeName, keysMap, apiData, separator) {
    if (!keysMap || typeof keysMap !== 'object') return;
    for (const [member, reference] of Object.entries(keysMap)) {
        const entry = typeof reference === 'string' ? apiData[reference] : null;
        const info = describeEntry(typeName, member, entry, apiData, { owner: typeName, separator: separator || '.' });
        if (info) addMemberName(typeName, member, info.callable, info.detail, info.doc);
        else addMemberName(typeName, member, false, 'property', '');
    }
}

function loadAutocompleteData(apiData) {
    if (!apiData || typeof apiData !== 'object') return;
    const instanceClasses = new Set();
    for (const key of Object.keys(apiData)) {
        const entry = apiData[key];
        if (!entry || typeof entry !== 'object') continue;
        let match = key.match(/^@luau\/global\/([^./]+)$/);
        if (match) {
            const name = match[1];
            if (entry.keys) {
                addGlobalName(name, 'module', 'library', describeGlobalDoc(name, entry), true);
                addApiMembers(name, entry.keys, apiData, '.');
            } else {
                const info = describeEntry('', name, entry, apiData, { global: true });
                addGlobalName(name, 'function', info && info.callable ? info.detail : name + '(...)', info ? info.doc : '', true);
            }
            continue;
        }
        match = key.match(/^@roblox\/global\/([^./]+)$/);
        if (match) {
            const name = match[1];
            if (entry.keys) {
                const isLibrary = builtinModuleNames.has(name);
                addGlobalName(name, isLibrary ? 'module' : 'class', isLibrary ? 'library' : 'datatype', describeGlobalDoc(name, entry), true);
                addApiMembers(name, entry.keys, apiData, '.');
                autocompleteClassDocs[name] = {
                    doc: cleanDocumentation(entry.documentation),
                    link: entry.learn_more_link || ''
                };
            } else {
                const info = describeEntry('', name, entry, apiData, { global: true });
                addGlobalName(name, 'function', info && info.callable ? info.detail : name + '(...)', info ? info.doc : '', true);
            }
            continue;
        }
        match = key.match(/^@roblox\/globaltype\/([^./]+)$/);
        if (match) {
            const className = match[1];
            if (entry.keys) {
                addApiMembers(className, entry.keys, apiData, ':');
                autocompleteClassDocs[className] = {
                    doc: cleanDocumentation(entry.documentation),
                    link: entry.learn_more_link || ''
                };
            }
            if (String(entry.learn_more_link || '').includes('/classes/')) instanceClasses.add(className);
            if (className.endsWith('Service') || builtinServiceNames.has(className)) {
                addServiceName(className, cleanDocumentation(entry.documentation), entry.learn_more_link || '');
            }
            continue;
        }
        match = key.match(/^@roblox\/enum\/([^./]+)$/);
        if (match) {
            const name = match[1];
            const items = entry.keys || {};
            if (!autocompleteEnums[name]) autocompleteEnums[name] = [];
            for (const [item, reference] of Object.entries(items)) {
                if (!autocompleteEnums[name].includes(item)) autocompleteEnums[name].push(item);
                const itemEntry = typeof reference === 'string' ? apiData[reference] : null;
                const itemDescription = itemEntry ? cleanDocumentation(itemEntry.documentation) : '';
                const itemDoc = ['```lua', 'Enum.' + name + '.' + item, '```'];
                if (itemDescription) itemDoc.push('', itemDescription);
                if (itemEntry && itemEntry.learn_more_link) itemDoc.push('', '[Documentation](' + itemEntry.learn_more_link + ')');
                autocompleteMeta['Enum.' + name + '.' + item] = {
                    callable: false,
                    detail: 'Enum.' + name,
                    doc: itemDoc.join('\n')
                };
            }
        }
    }
    if (autocompleteSet.has('Instance')) {
        for (const className of instanceClasses) {
            if (className !== 'Instance') mergeMemberSet(className, 'Instance');
        }
    }
    for (const className of autocompleteSet.keys()) inheritClassMembers(className);
    addDataModelServiceMembers();
    applyBuiltinGlobalDocs();
    seedExecutorCompletions();
    invalidateLuauGlobals();
    refreshLuauAnalysis();
}

function executorDoc(signature, summary, returns) {
    const lines = ['```lua', signature, '```'];
    if (summary) lines.push('', summary);
    if (returns) lines.push('', '**Returns**', '', '- ' + returns);
    return lines.join('\n');
}

function registerExecutorLibrary(name, typeName, detail, summary) {
    const existing = autocompleteGlobals.get(name);
    if (!existing || !existing.doc) {
        addGlobalName(name, 'module', detail, executorDoc(detail, summary), true);
    }
    if (typeName && typeName !== name) globalTypeAliases[name] = typeName;
}

function registerExecutorMember(typeName, name, signature, summary, options) {
    const opts = options || {};
    const callable = opts.callable !== false;
    const detail = opts.detail || signature;
    const doc = executorDoc(signature, summary, opts.returns);
    addMemberName(typeName, name, callable, detail, doc);
    if (opts.propertyType) executorMemberPropertyTypes[typeName + '.' + name] = opts.propertyType;
    if (opts.returnType) executorMemberReturnTypes[typeName + '.' + name] = opts.returnType;
}

function seedExecutorCompletions() {
    for (const [name, signature, summary, returns] of executorGlobalFunctions) {
        const existing = autocompleteGlobals.get(name);
        if (existing && existing.doc) continue;
        addGlobalName(name, 'function', signature, executorDoc(signature, summary, returns), true);
    }

    registerExecutorLibrary('base64', 'base64', 'base64', 'Base64 encoding and decoding helpers.');
    registerExecutorMember('base64', 'encode', 'base64.encode(data)', 'Encodes `data` as a standard base64 string.', { returns: '`string`' });
    registerExecutorMember('base64', 'decode', 'base64.decode(data)', 'Decodes a base64 string back into raw bytes.', { returns: '`string`' });

    registerExecutorLibrary('crypt', 'crypt', 'crypt', 'Hashing, HMAC, random bytes, AES, base64, and LZ4 helpers.');
    registerExecutorMember('crypt', 'base64encode', 'crypt.base64encode(data)', 'Encodes `data` as a standard base64 string.', { returns: '`string`' });
    registerExecutorMember('crypt', 'base64decode', 'crypt.base64decode(data)', 'Decodes a base64 string back into raw bytes.', { returns: '`string`' });
    registerExecutorMember('crypt', 'base64_encode', 'crypt.base64_encode(data)', 'Alias of `crypt.base64encode(data)`. Encodes `data` as base64.', { returns: '`string`' });
    registerExecutorMember('crypt', 'base64_decode', 'crypt.base64_decode(data)', 'Alias of `crypt.base64decode(data)`. Decodes a base64 string.', { returns: '`string`' });
    registerExecutorMember('crypt', 'base64', 'crypt.base64', 'Table containing `encode` and `decode` base64 helpers.', { callable: false, detail: 'crypt.base64', propertyType: 'crypt.base64' });
    registerExecutorMember('crypt.base64', 'encode', 'crypt.base64.encode(data)', 'Encodes `data` as a standard base64 string.', { returns: '`string`' });
    registerExecutorMember('crypt.base64', 'decode', 'crypt.base64.decode(data)', 'Decodes a base64 string back into raw bytes.', { returns: '`string`' });
    registerExecutorMember('crypt', 'hash', 'crypt.hash(data, algorithm)', 'Hashes `data` and returns a lowercase hex digest. Supported algorithms: `md5`, `sha1`, `sha224`, `sha256`, `sha384`, `sha512`, `sha3_224`, `sha3_256`, `sha3_384`, `sha3_512`, and `keccak256`.', { returns: '`string`' });
    registerExecutorMember('crypt', 'hmac', 'crypt.hmac(key, message, algorithm)', 'Computes an HMAC over `message` with `key` using the selected hash algorithm and returns the base64-encoded digest.', { returns: '`string`' });
    registerExecutorMember('crypt', 'random', 'crypt.random(size)', 'Returns `size` cryptographically random raw bytes (maximum 1 MiB).', { returns: '`string`' });
    registerExecutorMember('crypt', 'generatebytes', 'crypt.generatebytes(size)', 'Returns `size` random bytes encoded as base64.', { returns: '`string`' });
    registerExecutorMember('crypt', 'generatekey', 'crypt.generatekey()', 'Returns 32 random bytes encoded as base64.', { returns: '`string`' });
    registerExecutorMember('crypt', 'generateblocksize', 'crypt.generateblocksize(algorithm)', 'Returns the hash block size in bytes for `algorithm`.', { returns: '`number`' });
    registerExecutorMember('crypt', 'encrypt', 'crypt.encrypt(data, key, vector, mode)', 'Encrypts `data` with AES and returns base64 ciphertext plus the base64 IV when the mode uses one. Key is 16, 24, or 32 bytes (raw or base64); `mode` defaults to CBC and supports ECB, CBC, CFB, OFB, and CTR.', { returns: '`string, string?`' });
    registerExecutorMember('crypt', 'decrypt', 'crypt.decrypt(data, key, vector, mode)', 'Decrypts AES data using the same key and mode options as `crypt.encrypt` and returns the raw plaintext.', { returns: '`string`' });
    registerExecutorMember('crypt', 'lz4compress', 'crypt.lz4compress(data)', 'Compresses `data` with LZ4.', { returns: '`string`' });
    registerExecutorMember('crypt', 'lz4decompress', 'crypt.lz4decompress(data, size)', 'Decompresses LZ4 data to the expected `size` in bytes.', { returns: '`string`' });
    registerExecutorMember('crypt', 'l4zcompress', 'crypt.l4zcompress(data)', 'Alias of `crypt.lz4compress(data)`. Compresses `data` with LZ4.', { returns: '`string`' });
    registerExecutorMember('crypt', 'l4zdecompress', 'crypt.l4zdecompress(data, size)', 'Alias of `crypt.lz4decompress(data, size)`. Decompresses LZ4 data.', { returns: '`string`' });
    registerExecutorMember('crypt', 'lz4', 'crypt.lz4', 'Table containing `compress` and `decompress` LZ4 helpers.', { callable: false, detail: 'crypt.lz4', propertyType: 'crypt.lz4' });
    registerExecutorMember('crypt.lz4', 'compress', 'crypt.lz4.compress(data)', 'Compresses `data` with LZ4.', { returns: '`string`' });
    registerExecutorMember('crypt.lz4', 'decompress', 'crypt.lz4.decompress(data, size)', 'Decompresses LZ4 data to the expected `size` in bytes.', { returns: '`string`' });

    registerExecutorLibrary('http', 'http', 'http', 'HTTP helper library.');
    registerExecutorMember('http', 'request', 'http.request(options)', 'Alias of `request(options)`. Performs an HTTP request and returns the response table.', { returns: '`{ Success, Body, StatusCode, StatusMessage, Headers }`' });

    registerExecutorLibrary('debug', 'debug', 'debug', 'Luau debug inspection and prototype manipulation library.');
    registerExecutorMember('debug', 'info', 'debug.info(target, options)', 'Returns the requested information about a function, `ProtoProxy`, or stack level. `options` is a string of flags from `slnaf`, and the selected values are returned directly. Also accepts `(thread, level, options)`.', { returns: '`...any`' });
    registerExecutorMember('debug', 'getinfo', 'debug.getinfo(target, options)', 'Returns a table describing a function, `ProtoProxy`, or stack level. `options` is a string of flags from `sSlnuaf` and defaults to `"slnuaf"`.', { returns: '`table?`' });
    registerExecutorMember('debug', 'getupvalues', 'debug.getupvalues(fn)', 'Returns a table of upvalue values for a Lua function. Returns an empty table for an inactive `ProtoProxy`.', { returns: '`table`' });
    registerExecutorMember('debug', 'getconstants', 'debug.getconstants(fn)', 'Returns a table containing the constants used by a Lua function\'s prototype or a `ProtoProxy`.', { returns: '`table`' });
    registerExecutorMember('debug', 'getproto', 'debug.getproto(fn, index, activated)', 'Returns the nested prototype at `index` as a `ProtoProxy`. When `activated` is `true`, returns a table of activated functions captured up the prototype chain.', { returns: '`ProtoProxy | table`' });
    registerExecutorMember('debug', 'getprotos', 'debug.getprotos(fn)', 'Returns a table of nested `ProtoProxy` objects defined by a Lua function.', { returns: '`table`' });
    registerExecutorMember('debug', 'getupvalue', 'debug.getupvalue(fn, index)', 'Returns the value of the upvalue at `index` from a Lua function. Returns `nil` for an inactive `ProtoProxy`.', { returns: '`any?`' });
    registerExecutorMember('debug', 'setupvalue', 'debug.setupvalue(fn, index, value)', 'Sets the upvalue at `index` on a Lua function to `value`.');
    registerExecutorMember('debug', 'getconstant', 'debug.getconstant(fn, index)', 'Returns the constant at `index` from a Lua function\'s prototype or a `ProtoProxy`.', { returns: '`any`' });
    registerExecutorMember('debug', 'setconstant', 'debug.setconstant(fn, index, value)', 'Replaces the constant at `index` in a Lua function\'s prototype or a `ProtoProxy`.', { returns: '`boolean`' });
    registerExecutorMember('debug', 'getstack', 'debug.getstack(level, index)', 'Returns a snapshot of the stack values at `level`, or the single value at `index`. Accepts `(thread, level, index)` to inspect another thread.', { returns: '`any`' });
    registerExecutorMember('debug', 'setstack', 'debug.setstack(level, index, value)', 'Sets the stack value at `index` for `level` to `value`. Accepts `(thread, level, index, value)` to modify another thread.', { returns: '`boolean`' });

    registerExecutorLibrary('Drawing', 'Drawing', 'Drawing', 'Executor drawing library backed by Roblox GUI objects.');
    registerExecutorMember('Drawing', 'new', 'Drawing.new(drawingType)', 'Creates a drawing object. Valid types are `Line`, `Square`, `Rectangle`, `Circle`, `Text`, `Image`, `Triangle`, and `Quad`.', { returns: '`DrawingObject`', returnType: 'DrawingObject' });
    registerExecutorMember('Drawing', 'Fonts', 'Drawing.Fonts', 'Font presets for `Text` drawings: `UI = 0`, `System = 1`, `Plex = 2`, `Monospace = 3`.', { callable: false, detail: 'Drawing.Fonts', propertyType: 'Drawing.Fonts' });
    registerExecutorMember('Drawing.Fonts', 'UI', 'Drawing.Fonts.UI', 'UI font preset (`0`).', { callable: false, detail: '`0`' });
    registerExecutorMember('Drawing.Fonts', 'System', 'Drawing.Fonts.System', 'System font preset (`1`).', { callable: false, detail: '`1`' });
    registerExecutorMember('Drawing.Fonts', 'Plex', 'Drawing.Fonts.Plex', 'Plex font preset (`2`).', { callable: false, detail: '`2`' });
    registerExecutorMember('Drawing.Fonts', 'Monospace', 'Drawing.Fonts.Monospace', 'Monospace font preset (`3`).', { callable: false, detail: '`3`' });
    const drawingProperties = [
        ['Visible', 'boolean', 'Controls whether the drawing is rendered.'],
        ['Color', 'Color3', 'Primary drawing color.'],
        ['Transparency', 'number', 'Transparency from `0` (opaque) to `1` (invisible).'],
        ['ZIndex', 'number', 'Render order relative to other GUI objects.'],
        ['From', 'Vector2', 'Line start point.'],
        ['To', 'Vector2', 'Line end point.'],
        ['Thickness', 'number', 'Stroke thickness for Line, Square, Rectangle, Circle, Triangle, and Quad drawings.'],
        ['Size', 'Vector2 | number', 'Vector2 dimensions for Square, Rectangle, and Image; text size number for Text drawings.'],
        ['Position', 'Vector2', 'Top-left position for Square, Rectangle, Circle, Text, and Image drawings.'],
        ['Filled', 'boolean', 'Whether Square, Rectangle, Circle, Triangle, or Quad drawings are filled.'],
        ['Radius', 'number', 'Circle radius in pixels.'],
        ['NumSides', 'number', 'Number of polygon sides used to approximate a Circle (default `64`).'],
        ['PointA', 'Vector2', 'First point for Triangle and Quad drawings.'],
        ['PointB', 'Vector2', 'Second point for Triangle and Quad drawings.'],
        ['PointC', 'Vector2', 'Third point for Triangle and Quad drawings.'],
        ['PointD', 'Vector2', 'Fourth point for Quad drawings.'],
        ['Text', 'string', 'Text content for Text drawings.'],
        ['Center', 'boolean', 'Centers text horizontally around `Position`.'],
        ['Outline', 'boolean', 'Draws a stroke around Text drawings.'],
        ['OutlineColor', 'Color3', 'Text stroke color.'],
        ['Font', 'number', 'Font preset index from `Drawing.Fonts`.'],
        ['TextBounds', 'Vector2', 'Read-only measured text bounds for Text drawings.'],
        ['Data', 'string', 'Image asset URI or content string for Image drawings.'],
        ['Rounding', 'number', 'Corner rounding in pixels for Image drawings.']
    ];
    for (const [name, detail, summary] of drawingProperties) {
        registerExecutorMember('DrawingObject', name, 'drawing.' + name, summary, { callable: false, detail: detail });
    }
    registerExecutorMember('DrawingObject', 'Remove', 'drawing:Remove()', 'Destroys the underlying GUI object and removes the drawing from the cache.');
    registerExecutorMember('DrawingObject', 'Destroy', 'drawing:Destroy()', 'Alias of `drawing:Remove()`. Destroys the drawing object.');

    registerExecutorLibrary('MessageBox', 'MessageBox', 'MessageBox', 'Custom message box builder.');
    registerExecutorMember('MessageBox', 'new', 'MessageBox.new(options)', 'Creates a custom dialog. `options` accepts `Title`, `Text`, `Buttons` (table of labels), `Duration`, `Yield`, `Icon` (preset name or number), and `Callback`.', { returns: '`MessageBoxDialog`', returnType: 'MessageBoxDialog' });
    registerExecutorMember('MessageBox', 'Icons', 'MessageBox.Icons', 'Icon presets: `Error = 1`, `Question = 2`, `Warning = 3`, `Information = 4`.', { callable: false, detail: 'MessageBox.Icons', propertyType: 'MessageBox.Icons' });
    registerExecutorMember('MessageBox.Icons', 'Error', 'MessageBox.Icons.Error', 'Error icon preset (`1`).', { callable: false, detail: '`1`' });
    registerExecutorMember('MessageBox.Icons', 'Question', 'MessageBox.Icons.Question', 'Question icon preset (`2`).', { callable: false, detail: '`2`' });
    registerExecutorMember('MessageBox.Icons', 'Warning', 'MessageBox.Icons.Warning', 'Warning icon preset (`3`).', { callable: false, detail: '`3`' });
    registerExecutorMember('MessageBox.Icons', 'Information', 'MessageBox.Icons.Information', 'Information icon preset (`4`).', { callable: false, detail: '`4`' });
    registerExecutorMember('MessageBoxDialog', 'Show', 'dialog:Show()', 'Shows the dialog. Yields until the user responds unless `Yield = false` was passed.');
    registerExecutorMember('MessageBoxDialog', 'Close', 'dialog:Close()', 'Closes the dialog if it is currently open.');
    registerExecutorMember('MessageBoxDialog', 'Destroy', 'dialog:Destroy()', 'Alias of `dialog:Close()`.');
    registerExecutorMember('MessageBoxDialog', 'OnChoice', 'dialog:OnChoice(fn)', 'Registers a callback invoked with the selected button label.');

    registerExecutorLibrary('Regex', 'Regex', 'Regex', 'Regular expression helpers backed by the executor bridge (Python `re` syntax).');
    registerExecutorMember('Regex', 'new', 'Regex.new(pattern, flags?)', 'Compiles and validates a regular expression pattern. Optional `flags` supports `i` case-insensitive, `m` multiline, `s` dotall, `x` verbose, `a` ASCII, and `u` Unicode. Returns a `RegexPattern`.', { returns: '`RegexPattern`', returnType: 'RegexPattern' });
    registerExecutorMember('Regex', 'Escape', 'Regex.Escape(text)', 'Escapes regular expression metacharacters in `text`.', { returns: '`string`' });
    registerExecutorMember('RegexPattern', 'pattern', 'regex.pattern', 'The original pattern string (read-only).', { callable: false, detail: 'string' });
    registerExecutorMember('RegexPattern', 'flags', 'regex.flags', 'Normalized regular expression flags (read-only).', { callable: false, detail: 'string' });
    registerExecutorMember('RegexPattern', 'Match', 'regex:Match(text)', 'Searches `text` for the first match. Returns `nil` when there is no match, otherwise a match table with `Captures`, `Groups`, `Value`, `Start`, and `End`.', { returns: '`RegexMatch?`' });
    registerExecutorMember('RegexPattern', 'MatchAll', 'regex:MatchAll(text, limit?)', 'Returns an array of all matches in `text`, optionally capped by `limit` (0 or nil for all).', { returns: '`{ RegexMatch }`' });
    registerExecutorMember('RegexPattern', 'FindAll', 'regex:FindAll(text, limit?)', 'Alias of `regex:MatchAll(text, limit?)`.', { returns: '`{ RegexMatch }`' });
    registerExecutorMember('RegexPattern', 'Replace', 'regex:Replace(text, replacement, count?)', 'Replaces matches of the pattern in `text` with `replacement` using Python replacement syntax (`\\1`, `\\g<name>`). Replaces all matches unless `count` is positive.', { returns: '`string`' });
    registerExecutorMember('RegexPattern', 'Split', 'regex:Split(text, limit?)', 'Splits `text` at pattern matches, optionally capped by `limit` (0 or nil for all). Captured groups are included in the result.', { returns: '`{ string }`' });
    registerExecutorMember('RegexPattern', 'Test', 'regex:Test(text)', 'Returns `true` if the pattern matches anywhere in `text`, otherwise `false`.', { returns: '`boolean`' });
    registerExecutorMember('RegexPattern', 'IsMatch', 'regex:IsMatch(text)', 'Alias of `regex:Test(text)`.', { returns: '`boolean`' });
    registerExecutorMember('RegexMatch', 'Captures', 'match.Captures', 'Full match at index 1 followed by numbered capture groups (unmatched groups are empty strings).', { callable: false, detail: '{ string }' });
    registerExecutorMember('RegexMatch', 'Groups', 'match.Groups', 'Map of named capture groups to their matched strings.', { callable: false, detail: '{ [string]: string }' });
    registerExecutorMember('RegexMatch', 'Value', 'match.Value', 'The full matched substring.', { callable: false, detail: 'string' });
    registerExecutorMember('RegexMatch', 'Start', 'match.Start', '1-based inclusive start position of the match.', { callable: false, detail: 'number' });
    registerExecutorMember('RegexMatch', 'End', 'match.End', '1-based inclusive end position of the match.', { callable: false, detail: 'number' });

    registerExecutorLibrary('WebSocket', 'WebSocket', 'WebSocket', 'WebSocket client library.');
    registerExecutorLibrary('websocket', 'WebSocket', 'WebSocket', 'Alias of `WebSocket`. WebSocket client library.');
    registerExecutorMember('WebSocket', 'connect', 'WebSocket.connect(url)', 'Opens a WebSocket connection to `url`. Call with dot syntax (`WebSocket.connect(url)`).', { returns: '`WebSocketConnection`', returnType: 'WebSocketConnection' });
    registerExecutorMember('WebSocket', 'Connect', 'WebSocket.Connect(url)', 'Alias of `WebSocket.connect(url)`. Opens a WebSocket connection.', { returns: '`WebSocketConnection`', returnType: 'WebSocketConnection' });
    registerExecutorMember('WebSocketConnection', 'Id', 'connection.Id', 'Bridge identifier for the active WebSocket connection.', { callable: false, detail: 'string' });
    registerExecutorMember('WebSocketConnection', 'OnMessage', 'connection.OnMessage', 'Signal fired with each received message string.', { callable: false, detail: 'WebSocketSignal', propertyType: 'WebSocketSignal' });
    registerExecutorMember('WebSocketConnection', 'OnClose', 'connection.OnClose', 'Signal fired when the connection closes.', { callable: false, detail: 'WebSocketSignal', propertyType: 'WebSocketSignal' });
    registerExecutorMember('WebSocketConnection', 'OnError', 'connection.OnError', 'Signal fired with an error message when the connection fails.', { callable: false, detail: 'WebSocketSignal', propertyType: 'WebSocketSignal' });
    registerExecutorMember('WebSocketConnection', 'Send', 'connection:Send(data)', 'Sends `data` as a text frame.');
    registerExecutorMember('WebSocketConnection', 'Close', 'connection:Close()', 'Closes the WebSocket connection and disconnects it from the poll loop.');
    registerExecutorMember('WebSocketSignal', 'Connect', 'signal:Connect(callback)', 'Connects `callback` to the signal and returns a subscription.', { returns: '`WebSocketSubscription`', returnType: 'WebSocketSubscription' });
    registerExecutorMember('WebSocketSignal', 'Once', 'signal:Once(callback)', 'Connects `callback` for the next event only and returns a subscription.', { returns: '`WebSocketSubscription`', returnType: 'WebSocketSubscription' });
    registerExecutorMember('WebSocketSignal', 'Wait', 'signal:Wait()', 'Yields until the next event fires and returns the event arguments.', { returns: '`...any`' });
    registerExecutorMember('WebSocketSignal', 'Fire', 'signal:Fire(...)', 'Fires the signal with the given arguments, resuming waiting threads and invoking connected callbacks.');
    registerExecutorMember('WebSocketSubscription', 'Disconnect', 'subscription:Disconnect()', 'Disconnects the callback from the signal.');

    const dataModelExecutorMembers = [
        ['HttpGet', 'game:HttpGet(url, nocache)', 'Downloads the text at `url`, caching unless `nocache = true`.', '`string`'],
        ['HttpGetAsync', 'game:HttpGetAsync(url, nocache)', 'Alias of `game:HttpGet(url, nocache)`. Downloads text from `url`.', '`string`'],
        ['httpget', 'game:httpget(url, nocache)', 'Alias of `game:HttpGet(url, nocache)`. Downloads text from `url`.', '`string`'],
        ['http_get', 'game:http_get(url, nocache)', 'Alias of `game:HttpGet(url, nocache)`. Downloads text from `url`.', '`string`'],
        ['HttpPost', 'game:HttpPost(url, body, contenttype)', 'Sends an HTTP POST with `body` and returns the response body. Optional `contenttype` sets the `Content-Type` header.', '`string`'],
        ['HttpPostAsync', 'game:HttpPostAsync(url, body, contenttype)', 'Alias of `game:HttpPost(url, body, contenttype)`. Returns the response body.', '`string`'],
        ['FindService', 'game:FindService(serviceName)', 'Returns a protected proxy for the named service if it exists, or `nil`.', '`Instance?`'],
        ['Service', 'game:Service(serviceName)', 'Returns a protected proxy for the named service. Equivalent to `game:GetService(serviceName)`.', '`Instance`']
    ];
    for (const [name, signature, summary, returns] of dataModelExecutorMembers) {
        addMemberName('DataModel', name, true, signature, executorDoc(signature, summary, returns));
    }
}

function seedBuiltinCompletions() {
    for (const keyword of luaKeywords) addGlobalName(keyword, 'keyword', 'Lua keyword');
    for (const constant of luaConstants) addGlobalName(constant, 'constant', 'Lua constant');
    for (const name of builtinGlobalFunctions) addGlobalName(name, 'function', name + '(...)');
    for (const name of builtinGlobalNames) {
        if (builtinModuleNames.has(name)) addGlobalName(name, 'module', 'library');
        else if (builtinVariableNames.has(name)) addGlobalName(name, 'variable', 'global');
        else addGlobalName(name, 'class', 'datatype');
    }
    for (const [name, members] of Object.entries(builtinLibraries)) {
        addGlobalName(name, 'module', 'library');
        for (const member of members) addMemberName(name, member, true, member + '(...)');
    }
    for (const [name, spec] of Object.entries(builtinTypes)) {
        for (const member of spec.methods || []) addMemberName(name, member, true, member + '(...)');
        for (const member of spec.props || []) addMemberName(name, member, false, 'property');
    }
    addGlobalName('Enum', 'module', 'Roblox enums', '', true);
    for (const name of builtinServiceNames) addServiceName(name, '', '');
    addDataModelServiceMembers();
    addMemberName('RBXScriptSignal', 'Connect', true, 'Connect(callback)',
        '```lua\nRBXScriptSignal:Connect(callback)\n```\n\nConnects the given function to the event and returns an `RBXScriptConnection`.');
    addMemberName('RBXScriptSignal', 'Once', true, 'Once(callback)',
        '```lua\nRBXScriptSignal:Once(callback)\n```\n\nConnects the given function to the event so it runs only the next time the event fires, then disconnects automatically.');
    addMemberName('RBXScriptSignal', 'ConnectParallel', true, 'ConnectParallel(callback)',
        '```lua\nRBXScriptSignal:ConnectParallel(callback)\n```\n\nConnects the given function to run in parallel when the event fires.');
    addMemberName('RBXScriptSignal', 'Wait', true, 'Wait()',
        '```lua\nRBXScriptSignal:Wait()\n```\n\nYields the current thread until the event fires and returns the arguments passed by the event.');
    addMemberName('RBXScriptConnection', 'Disconnect', true, 'Disconnect()',
        '```lua\nRBXScriptConnection:Disconnect()\n```\n\nDisconnects the connection so the callback is no longer called.');
    addMemberName('RBXScriptConnection', 'Connected', false, 'property',
        '```lua\nRBXScriptConnection.Connected\n```\n\nWhether the connection is still connected.');
    addGlobalName('RBXScriptSignal', 'class', 'RBXScriptSignal',
        '```lua\nRBXScriptSignal\n```\n\nAn event signal that can be connected to and waited on with `Connect`, `Once`, `ConnectParallel`, and `Wait`.', true);
    addGlobalName('RBXScriptConnection', 'class', 'RBXScriptConnection',
        '```lua\nRBXScriptConnection\n```\n\nA connection returned by `RBXScriptSignal:Connect` that can be disconnected.', true);
    addMemberName('DataModel', 'GetService', true, 'GetService(serviceName)',
        '```lua\nDataModel:GetService(serviceName)\n```\n\nReturns the service instance associated with the given service name.');
    addMemberName('Workspace', 'Raycast', true, 'Raycast(origin, direction, params)',
        '```lua\nWorkspace:Raycast(origin, direction, params)\n```\n\nCasts a ray from the given origin in the given direction and returns the first intersection.');
    addMemberName('Model', 'GetPivot', true, 'GetPivot()',
        '```lua\nModel:GetPivot()\n```\n\nReturns the pivot CFrame of the Model.');
    addMemberName('Model', 'PivotTo', true, 'PivotTo(targetCFrame)',
        '```lua\nModel:PivotTo(targetCFrame)\n```\n\nMoves the Model so its pivot is at the given CFrame.');
    applyBuiltinGlobalDocs();
    seedExecutorCompletions();
}
seedBuiltinCompletions();

function stripExpressionComment(expression) {
    let quote = '';
    for (let index = 0; index < expression.length; index++) {
        const char = expression[index];
        if (quote) {
            if (char === '\\') { index++; continue; }
            if (char === quote) quote = '';
            continue;
        }
        if (char === '"' || char === "'") { quote = char; continue; }
        if (char === '-' && expression[index + 1] === '-') return expression.slice(0, index);
    }
    return expression;
}

function splitChainSegments(expression) {
    const segments = [];
    let current = '';
    let parens = 0;
    let brackets = 0;
    let braces = 0;
    let quote = '';
    const push = () => {
        const text = current.trim();
        if (text) segments.push(text);
        current = '';
    };
    for (let index = 0; index < expression.length; index++) {
        const char = expression[index];
        if (quote) {
            current += char;
            if (char === '\\') {
                if (index + 1 < expression.length) current += expression[++index];
            } else if (char === quote) {
                quote = '';
            }
            continue;
        }
        if (char === '"' || char === "'") {
            quote = char;
            current += char;
            continue;
        }
        if (char === '(') { parens++; current += char; continue; }
        if (char === ')') { parens = Math.max(0, parens - 1); current += char; continue; }
        if (char === '[') { brackets++; current += char; continue; }
        if (char === ']') { brackets = Math.max(0, brackets - 1); current += char; continue; }
        if (char === '{') { braces++; current += char; continue; }
        if (char === '}') { braces = Math.max(0, braces - 1); current += char; continue; }
        if ((char === '.' || char === ':') && parens === 0 && brackets === 0 && braces === 0) {
            if (char === '.' && (expression[index - 1] === '.' || expression[index + 1] === '.')) {
                current += char;
                continue;
            }
            push();
            continue;
        }
        current += char;
    }
    push();
    return segments;
}

function parseChainSegment(segment) {
    const text = String(segment || '').trim();
    if (!text) return null;
    const bracketMatch = text.match(/^\[\s*(["'])([^"']+)\1\s*\]$/);
    if (bracketMatch) return { member: bracketMatch[2], call: false, args: '' };
    const match = text.match(/^([A-Za-z_][A-Za-z0-9_]*)(?:\s*\(([\s\S]*)\))?$/);
    if (!match) return null;
    return { member: match[1], call: match[2] !== undefined, args: match[2] || '' };
}

function firstStringArgument(args) {
    const match = String(args || '').match(/^\s*(["'])([A-Za-z0-9_]+)\1/);
    return match ? match[2] : null;
}

function inheritedMemberType(table, typeName, member) {
    if (!table || !typeName || !member) return null;
    const visited = new Set();
    let current = typeName;
    while (current && !visited.has(current)) {
        visited.add(current);
        const found = table[current + '.' + member];
        if (found) return found;
        current = builtinClassParents[current];
    }
    return null;
}

function memberPropertyType(typeName, member) {
    if (!typeName || !member) return null;
    const memberMeta = autocompleteMeta[typeName + '.' + member];
    if (memberMeta && (memberMeta.detail === 'RBXScriptSignal' || memberMeta.detail === 'WebSocketSignal')) return memberMeta.detail;
    const executorType = executorMemberPropertyTypes[typeName + '.' + member];
    if (executorType) return executorType;
    if (typeName === 'Model' && characterChildTypes[member]) return characterChildTypes[member];
    if (typeName === 'DataModel') {
        if (member === 'Workspace' || member === 'workspace') return 'Workspace';
        if (autocompleteServices.has(member)) return member;
        const lower = member.toLowerCase();
        if (lower === 'lighting' && autocompleteServices.has('Lighting')) return 'Lighting';
        if (lower === 'players' && autocompleteServices.has('Players')) return 'Players';
    }
    if (typeName === 'Players' && (member === 'LocalPlayer' || member === 'localPlayer')) return 'Player';
    return inheritedMemberType(apiMemberTypes.properties, typeName, member);
}

function memberReturnType(typeName, member) {
    if (!typeName || !member) return null;
    const executorType = executorMemberReturnTypes[typeName + '.' + member];
    if (executorType) return executorType;
    if (typeName === 'RBXScriptSignal' && (member === 'Connect' || member === 'Once' || member === 'ConnectParallel')) {
        return 'RBXScriptConnection';
    }
    return inheritedMemberType(apiMemberTypes.returns, typeName, member);
}

function resolveExpressionType(expression, model, source, depth, active) {
    const cleaned = stripExpressionComment(String(expression || '')).trim();
    if (!cleaned) return null;
    const segments = splitChainSegments(cleaned);
    if (!segments.length) return null;
    const first = parseChainSegment(segments[0]);
    if (!first) return null;
    let current = resolveIdentifierType(first.member, model, source, depth || 0, active);
    if (!current) return null;
    for (let index = 1; index < segments.length; index++) {
        const segment = parseChainSegment(segments[index]);
        if (!segment) return null;
        if (segment.call) {
            const argument = firstStringArgument(segment.args);
            if ((current === 'DataModel' || current === 'Workspace' || current === 'ServiceProvider') &&
                (segment.member === 'GetService' || segment.member === 'FindService') && argument) {
                current = argument;
            } else if (current === 'Instance' && segment.member === 'new' && argument) {
                current = argument;
            } else {
                current = memberReturnType(current, segment.member);
            }
        } else {
            current = memberPropertyType(current, segment.member);
        }
        if (!current) return null;
    }
    return current;
}

function resolveIdentifierType(name, model, source, depth, active) {
    if (!name) return null;
    if (name === 'Enum') return 'Enum';
    if (globalTypeAliases[name]) return globalTypeAliases[name];
    if (autocompleteSet.has(name)) return name;
    if (!model || depth > 6) return null;
    const activeNames = active || new Set();
    if (activeNames.has(name)) return null;
    const code = source || model.getValue();
    const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    activeNames.add(name);
    let resolved = null;
    const annotation = code.match(new RegExp("local\\s+" + escaped + "\\s*:\\s*([A-Za-z_][A-Za-z0-9_]*)"));
    if (annotation && (autocompleteSet.has(annotation[1]) || annotation[1] === 'Enum')) {
        resolved = annotation[1];
    }
    if (!resolved) {
        const pattern = new RegExp("(?:^|[^A-Za-z0-9_.:])" + escaped + "\\s*=(?!=)\\s*([^\\n;]+)", "g");
        let match;
        let lastValue = '';
        while ((match = pattern.exec(code)) !== null) {
            lastValue = match[1];
            if (pattern.lastIndex === match.index) pattern.lastIndex++;
        }
        if (lastValue) {
            resolved = resolveExpressionType(lastValue.trim(), model, code, depth + 1, activeNames);
        }
    }
    if (!resolved) {
        const lowerName = name.toLowerCase();
        if (lowerName === 'character' && autocompleteSet.has('Model')) resolved = 'Model';
        else if (lowerName === 'humanoid' && autocompleteSet.has('Humanoid')) resolved = 'Humanoid';
    }
    activeNames.delete(name);
    return resolved;
}

function resolveCompletionType(base, model) {
    return resolveIdentifierType(base, model, model ? model.getValue() : '', 0, new Set());
}

function expressionIsCharacter(expression, model, source, depth, active) {
    const cleaned = stripExpressionComment(String(expression || '')).trim();
    if (!cleaned || (depth || 0) > 4) return false;
    const segments = splitChainSegments(cleaned);
    if (!segments.length) return false;
    const last = parseChainSegment(segments[segments.length - 1]);
    if (!last) return false;
    if (!last.call && last.member === 'Character' && segments.length > 1) return true;
    if (segments.length === 1) {
        if (last.member.toLowerCase() === 'character') return true;
        if (!model) return false;
        const code = source || model.getValue();
        const escaped = last.member.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const pattern = new RegExp("(?:^|[^A-Za-z0-9_.:])" + escaped + "\\s*=(?!=)\\s*([^\\n;]+)", "g");
        let match;
        let lastValue = '';
        while ((match = pattern.exec(code)) !== null) {
            lastValue = match[1];
            if (pattern.lastIndex === match.index) pattern.lastIndex++;
        }
        if (lastValue) {
            return expressionIsCharacter(lastValue.trim(), model, code, (depth || 0) + 1, active);
        }
    }
    return false;
}

function splitLuaList(text) {
    const parts = [];
    let current = '';
    let quote = '';
    let parens = 0;
    let brackets = 0;
    let braces = 0;
    for (let index = 0; index < text.length; index++) {
        const char = text[index];
        if (quote) {
            current += char;
            if (char === '\\') {
                if (index + 1 < text.length) current += text[++index];
            } else if (char === quote) {
                quote = '';
            }
            continue;
        }
        if (char === '"' || char === "'") { quote = char; current += char; continue; }
        if (char === '(') parens++;
        else if (char === ')') parens = Math.max(0, parens - 1);
        else if (char === '[') brackets++;
        else if (char === ']') brackets = Math.max(0, brackets - 1);
        else if (char === '{') braces++;
        else if (char === '}') braces = Math.max(0, braces - 1);
        if (char === ',' && parens === 0 && brackets === 0 && braces === 0) {
            parts.push(current.trim());
            current = '';
        } else {
            current += char;
        }
    }
    if (current.trim() || parts.length) parts.push(current.trim());
    return parts;
}

function stripLuaLineComment(line) {
    let quote = '';
    for (let index = 0; index < line.length; index++) {
        const char = line[index];
        if (quote) {
            if (char === '\\') { index++; continue; }
            if (char === quote) quote = '';
            continue;
        }
        if (char === '"' || char === "'") { quote = char; continue; }
        if (char === '-' && line[index + 1] === '-') return line.slice(0, index);
    }
    return line;
}

function findTopLevelEquals(text) {
    let quote = '';
    let parens = 0;
    let brackets = 0;
    let braces = 0;
    for (let index = 0; index < text.length; index++) {
        const char = text[index];
        if (quote) {
            if (char === '\\') { index++; continue; }
            if (char === quote) quote = '';
            continue;
        }
        if (char === '"' || char === "'") { quote = char; continue; }
        if (char === '(') parens++;
        else if (char === ')') parens = Math.max(0, parens - 1);
        else if (char === '[') brackets++;
        else if (char === ']') brackets = Math.max(0, brackets - 1);
        else if (char === '{') braces++;
        else if (char === '}') braces = Math.max(0, braces - 1);
        if (char === '=' && parens === 0 && brackets === 0 && braces === 0 && text[index - 1] !== '=' && text[index + 1] !== '=') return index;
    }
    return -1;
}

function luaTokens(source) {
    const tokens = [];
    let index = 0;
    while (index < source.length) {
        const char = source[index];
        if (char === '-' && source[index + 1] === '-') {
            const longComment = source.slice(index).match(/^--\[(=*)\[/);
            if (longComment) {
                const endMarker = ']' + longComment[1] + ']';
                const endIndex = source.indexOf(endMarker, index + longComment[0].length);
                index = endIndex === -1 ? source.length : endIndex + endMarker.length;
            } else {
                const nextLine = source.indexOf('\n', index);
                index = nextLine === -1 ? source.length : nextLine + 1;
            }
            continue;
        }
        if (char === '"' || char === "'") {
            const quote = char;
            index++;
            while (index < source.length) {
                const inner = source[index];
                if (inner === '\\') { index += 2; continue; }
                if (inner === quote) { index++; break; }
                if (inner === '\n') break;
                index++;
            }
            continue;
        }
        if (char === '[' && source[index + 1] === '[') {
            const endIndex = source.indexOf(']]', index + 2);
            index = endIndex === -1 ? source.length : endIndex + 2;
            continue;
        }
        if (/[A-Za-z_]/.test(char)) {
            let end = index + 1;
            while (end < source.length && /[A-Za-z0-9_]/.test(source[end])) end++;
            tokens.push({ word: source.slice(index, end), start: index, end: end });
            index = end;
            continue;
        }
        index++;
    }
    return tokens;
}

function functionBlockPreview(source, startIndex, signatureEnd) {
    const body = source.slice(signatureEnd);
    const tokens = luaTokens(body);
    const stack = ['function'];
    let pendingLoopDo = 0;
    let endIndex = source.length;
    for (const token of tokens) {
        const word = token.word;
        if (word === 'function') stack.push('function');
        else if (word === 'if') stack.push('if');
        else if (word === 'for' || word === 'while') { stack.push('loop'); pendingLoopDo++; }
        else if (word === 'do') {
            if (pendingLoopDo > 0) pendingLoopDo--;
            else stack.push('do');
        } else if (word === 'repeat') stack.push('repeat');
        else if (word === 'until') {
            if (stack[stack.length - 1] === 'repeat') stack.pop();
        } else if (word === 'end') {
            if (stack.length <= 1) {
                endIndex = signatureEnd + token.end;
                break;
            }
            stack.pop();
        }
    }
    return source.slice(startIndex, endIndex).trim();
}

function truncatePreview(text, limit) {
    const value = String(text || '').replace(/\s+$/, '');
    return value.length > limit ? value.slice(0, limit - 3) + '...' : value;
}

function literalKind(value) {
    const text = String(value || '').trim();
    if (!text) return '';
    if ((text[0] === '"' && text[text.length - 1] === '"') || (text[0] === "'" && text[text.length - 1] === "'") ||
        text.startsWith('[[') || text.startsWith('[=')) return 'string';
    if (/^-?\d+(?:\.\d+)?$/.test(text)) return 'number';
    if (text === 'true' || text === 'false') return 'boolean';
    if (text === 'nil') return 'nil';
    if (text.startsWith('{') && text.endsWith('}')) return 'table';
    if (text.startsWith('function')) return 'function';
    return 'expression';
}

function collectLocalSymbols(source) {
    const symbols = new Map();
    const text = String(source || '');
    const lines = text.split('\n');
    const lineOffsets = [];
    let offset = 0;
    for (const line of lines) {
        lineOffsets.push(offset);
        offset += line.length + 1;
    }
    const add = (name, kind, detail, doc) => {
        if (!name || !/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)) return null;
        let symbol = symbols.get(name);
        if (!symbol) {
            symbol = { name: name, kind: kind, detail: detail, doc: doc || '' };
            symbols.set(name, symbol);
        }
        return symbol;
    };
    const addParams = (params, lineNumber) => {
        for (const raw of splitLuaList(params || '')) {
            const param = raw.trim().replace(/^\.\.\./, '').split(':')[0].trim();
            if (!param || param === 'self') continue;
            const symbol = add(param, 'variable', 'parameter', '');
            if (symbol && !symbol.doc) {
                symbol.doc = ['```lua', param, '```', '', 'Parameter - line ' + lineNumber].join('\n');
            }
        }
    };
    const displayText = value => truncatePreview(String(value || '').trim().replace(/\s+/g, ' '), 96).replace(/`/g, "'");
    const codePreview = (preview) => {
        const previewLines = preview.split('\n');
        if (previewLines.length <= 12) return preview;
        return previewLines.slice(0, 10).join('\n') + '\n    -- ...\n' + previewLines[previewLines.length - 1];
    };
    for (let lineIndex = 0; lineIndex < lines.length; lineIndex++) {
        const rawLine = lines[lineIndex];
        const stripped = stripLuaLineComment(rawLine);
        const line = stripped.trim();
        if (!line) continue;
        const lineNumber = lineIndex + 1;
        const localFunctionMatch = rawLine.match(/^\s*local\s+function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)/);
        if (localFunctionMatch) {
            const name = localFunctionMatch[1];
            const params = localFunctionMatch[2].trim();
            const signatureEnd = lineOffsets[lineIndex] + localFunctionMatch[0].length;
            const preview = codePreview(functionBlockPreview(text, lineOffsets[lineIndex], signatureEnd));
            const paramList = splitLuaList(params).map(p => p.trim().split(':')[0].trim()).filter(p => p && p !== 'self');
            const docLines = ['```lua', preview, '```', '', 'Local function - line ' + lineNumber];
            if (paramList.length) {
                docLines.push('', '**Parameters**', '');
                for (const param of paramList) docLines.push('- `' + param + '`');
            } else {
                docLines.push('', 'No parameters.');
            }
            const symbol = add(name, 'function', params ? 'local function(' + params + ')' : 'local function', docLines.join('\n'));
            if (symbol) symbol.detail = params ? 'local function(' + params + ')' : 'local function';
            addParams(params, lineNumber);
            continue;
        }
        const globalFunctionMatch = rawLine.match(/^\s*function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)/);
        if (globalFunctionMatch) {
            const name = globalFunctionMatch[1];
            const params = globalFunctionMatch[2].trim();
            const signatureEnd = lineOffsets[lineIndex] + globalFunctionMatch[0].length;
            const preview = codePreview(functionBlockPreview(text, lineOffsets[lineIndex], signatureEnd));
            const paramList = splitLuaList(params).map(p => p.trim().split(':')[0].trim()).filter(p => p && p !== 'self');
            const docLines = ['```lua', preview, '```', '', 'Global function - line ' + lineNumber];
            if (paramList.length) {
                docLines.push('', '**Parameters**', '');
                for (const param of paramList) docLines.push('- `' + param + '`');
            } else {
                docLines.push('', 'No parameters.');
            }
            add(name, 'function', params ? 'function(' + params + ')' : 'function', docLines.join('\n'));
            addParams(params, lineNumber);
            continue;
        }
        const localMatch = line.match(/^local\s+(?!function\b)(.+)$/);
        if (localMatch) {
            const declaration = localMatch[1];
            const equalsIndex = findTopLevelEquals(declaration);
            const namesPart = equalsIndex === -1 ? declaration : declaration.slice(0, equalsIndex);
            const valuesPart = equalsIndex === -1 ? '' : declaration.slice(equalsIndex + 1);
            const names = splitLuaList(namesPart);
            const values = valuesPart ? splitLuaList(valuesPart) : [];
            const declarationLine = truncatePreview(line, 160);
            names.forEach((rawName, index) => {
                const typeSplit = rawName.split(':');
                const name = typeSplit[0].trim();
                const typeName = typeSplit.slice(1).join(':').trim();
                const value = (values[index] || '').trim();
                const docLines = ['```lua', declarationLine, '```', '', 'Local variable - line ' + lineNumber];
                if (typeName) docLines.push('', 'Type: `' + typeName + '`');
                if (value) {
                    docLines.push('', 'Currently set to `' + displayText(value) + '` (' + literalKind(value) + ')');
                } else {
                    docLines.push('', 'Currently unset.');
                }
                const symbol = add(name, 'variable', 'local variable', docLines.join('\n'));
                if (symbol) {
                    if (value) symbol.value = displayText(value);
                    if (typeName) symbol.typeName = typeName;
                }
            });
            continue;
        }
        const loopMatch = line.match(/^for\s+([A-Za-z_][A-Za-z0-9_]*(?:\s*,\s*[A-Za-z_][A-Za-z0-9_]*)*)\s+(?:=|in\b)/);
        if (loopMatch) {
            for (const raw of splitLuaList(loopMatch[1])) {
                const name = raw.trim();
                add(name, 'variable', 'loop variable', ['```lua', line, '```', '', 'Loop variable - line ' + lineNumber].join('\n'));
            }
        }
    }
    for (let lineIndex = 0; lineIndex < lines.length; lineIndex++) {
        const stripped = stripLuaLineComment(lines[lineIndex]).trim();
        const match = stripped.match(/^([A-Za-z_][A-Za-z0-9_]*)\s*=(?!=)\s*(.+)$/);
        if (!match) continue;
        const symbol = symbols.get(match[1]);
        if (!symbol || symbol.detail !== 'local variable') continue;
        const value = match[2].trim();
        if (!value) continue;
        symbol.value = displayText(value);
        if (!symbol.reassigned) {
            symbol.doc = symbol.doc.replace('Currently set to ', 'Initial value: ').replace('Currently unset.', 'Declared without a value.');
            symbol.reassigned = true;
        }
        symbol.doc += '\n\nReassigned to `' + displayText(value) + '` (' + literalKind(value) + ', line ' + (lineIndex + 1) + ')';
    }
    return symbols;
}

function trimChainPrefix(prefix) {
    const text = String(prefix || '');
    const cuts = [];
    const stack = [];
    let index = 0;
    while (index < text.length) {
        const char = text[index];
        if (char === '"' || char === "'") {
            const quote = char;
            index++;
            while (index < text.length) {
                if (text[index] === '\\') { index += 2; continue; }
                if (text[index] === quote) { index++; break; }
                index++;
            }
            continue;
        }
        if (char === '-' && text[index + 1] === '-') break;
        if (char === '(' || char === '[' || char === '{') {
            stack.push({ index: index });
            index++;
            continue;
        }
        if (char === ')' || char === ']' || char === '}') {
            if (stack.length) stack.pop();
            index++;
            continue;
        }
        if (char === '=' || char === ',' || char === ';') {
            if (char === '=' && (text[index - 1] === '=' || text[index + 1] === '=')) { index++; continue; }
            cuts.push({ index: index + 1, depth: stack.length });
            index++;
            continue;
        }
        if (/[A-Za-z_]/.test(char)) {
            let end = index + 1;
            while (end < text.length && /[A-Za-z0-9_]/.test(text[end])) end++;
            const word = text.slice(index, end);
            if (stack.length === 0 && (word === 'return' || word === 'and' || word === 'or' || word === 'not' || word === 'then' || word === 'do')) {
                cuts.push({ index: end, depth: 0 });
            }
            index = end;
            continue;
        }
        index++;
    }
    let cut = 0;
    if (stack.length) {
        cut = stack[stack.length - 1].index + 1;
        for (const candidate of cuts) {
            if (candidate.depth >= stack.length && candidate.index > cut) cut = candidate.index;
        }
    } else {
        for (const candidate of cuts) {
            if (candidate.depth === 0 && candidate.index > cut) cut = candidate.index;
        }
    }
    return text.slice(cut).trim();
}

function expressionBeforeCursor(lineText) {
    if (!lineText) return null;
    const text = String(lineText).replace(/\s+$/, '');
    if (!text) return null;
    let dotIndex = -1;
    const last = text[text.length - 1];
    if (last === '.' || last === ':') {
        dotIndex = text.length - 1;
        if (last === '.' && (text[dotIndex - 1] === '.' || text[dotIndex - 2] === '.')) return null;
    } else {
        const wordMatch = text.match(/[A-Za-z0-9_]+$/);
        if (!wordMatch) return null;
        const before = text.slice(0, text.length - wordMatch[0].length);
        if (before.endsWith('.') || before.endsWith(':')) dotIndex = before.length - 1;
        else return null;
        if (text[dotIndex - 1] === '.') return null;
    }
    const expression = trimChainPrefix(text.slice(0, dotIndex).trim());
    return expression || null;
}
const handles = ['top-left', 'top-right', 'bottom-left', 'bottom-right', 'left', 'right', 'top', 'bottom'];

const orgDuration = {};
let editors = {};
const editorFiles = {};
const editorKeys = {};
const editorViews = {};
const editorSubscriptions = {};
const editorSaveStates = {};
const closingTabs = new Set();
const tabElements = {};
let currentEditorId = 0;
let activeEditorId = null;
let activeTabElement = null;
let sharedEditor = null;
let editorWidth = 0;
let editorHeight = 0;
let resolveEditorReady;
const editorReady = new Promise(resolve => { resolveEditorReady = resolve; });
let injectionState = false;
let resizeState = false;
let tabsDirty = false;
let tabsRevision = 0;
let tabsSaving = false;
let statusRequestPending = false;
let workspaceFetching = false;
let workspaceRefreshQueued = false;
let scriptsFetching = false;
let scriptsRefreshQueued = false;
let windowResizeFrame = null;
let sidebarResizeFrame = null;
let sidebarResizeX = 0;
let sidebarEdge = 0;
let reduceMotion = false;

// Only known color roles reach CSS or Monaco. Store overrides so future defaults still apply.
const themeGroups = {
    Interface: {
        shell: ['Window', '#303030'], surface: ['Background', '#242424'],
        card: ['Cards', '#2b2b2b'], sidebar: ['File panel', '#282828'],
        text: ['Text', '#e2e2e2'], muted: ['Secondary text', '#b6b6b6'],
        popup: ['Menus & popups', '#303030'], line: ['Borders', '#454545']
    },
    Controls: {
        button: ['Buttons', '#383838'], hover: ['Hover', '#454545'],
        accent: ['Primary button', '#cfa77e'], accentText: ['Button text', '#1f1711'],
        active: ['Active tabs', '#454545'], selection: ['Selection', '#4a4a4a']
    },
    Editor: {
        editor: ['Editor background', '#242424'], code: ['Code text', '#d8d8d8'],
        numbers: ['Line numbers', '#8a8a8a'], cursor: ['Cursor', '#e2b68b'],
        currentLine: ['Current line', '#2c2c2c'], console: ['Console', '#242424']
    },
    Syntax: {
        keyword: ['Keywords', '#dd9382'], string: ['Strings', '#a9c68b'],
        comment: ['Comments', '#879389'], number: ['Numbers', '#dbb37e'],
        functionName: ['Functions', '#93c2dd'], global: ['Globals', '#8ec7be'],
        types: ['Types', '#8fc9aa'], parameter: ['Parameters', '#d4c4b0'],
        constants: ['Constants', '#e59a90'], operators: ['Operators', '#aeb7c0']
    },
    Alerts: {
        success: ['Success', '#93c9a3'], warning: ['Warning', '#e3bd82'], error: ['Error', '#e58f8f']
    }
};
const editorColors = {
    'editor.background':'editor', 'editor.foreground':'code', 'editor.lineHighlightBackground':'currentLine',
    'editor.selectionBackground':'selection', 'editorCursor.foreground':'cursor',
    'editorLineNumber.foreground':'numbers', 'editorLineNumber.activeForeground':'text',
    'editorWidget.background':'popup', 'editorWidget.border':'line', 'editorWidget.foreground':'text',
    'editorSuggestWidget.background':'popup', 'editorSuggestWidget.border':'line',
    'editorSuggestWidget.foreground':'text', 'editorSuggestWidget.selectedBackground':'active',
    'editorHoverWidget.background':'popup', 'editorHoverWidget.foreground':'text',
    'menu.background':'popup', 'menu.foreground':'text', 'menu.selectionBackground':'hover',
    'menu.selectionForeground':'text', 'menu.separatorBackground':'line', 'menu.border':'line',
    'input.background':'surface', 'input.foreground':'text', 'focusBorder':'muted',
    'editorError.foreground':'error', 'editorWarning.foreground':'warning'
};
const syntaxColors = {
    C586C0:'keyword', CE9178:'string', '608B4E':'comment', B5CEA8:'number', DCDCAA:'functionName',
    '569CD6':'global', '4EC9B0':'types', '9CDCFE':'parameter', '4FC1FF':'constants', B0C4DE:'operators',
    '007ACC':'global', FFA500:'constants', FF0000:'error'
};
const palette = {};
const defaults = {};
const colorFields = new Map();
const themeFields = document.getElementById('themeFields');
const themeSave = document.getElementById('themeSave');
const themeUndo = document.getElementById('themeUndo');
let updateEditorTheme = () => {};
let themeFrame = 0;
function scheduleEditorTheme() {
    if (themeFrame) return;
    themeFrame = requestAnimationFrame(() => {
        themeFrame = 0;
        updateEditorTheme();
    });
}
let appliedTheme = {name: 'Dark', colors: {}, image: '', dim: 70};
let imageData = '';
let dimming = 70;
let libraryNames = [];
let loadingLibrary = true;
let selectedCopy = null;
let savingColors = false;
const validColor = value => /^#[0-9a-f]{6}$/i.test(value);

document.querySelectorAll('.settings-rail nav button').forEach(button => {
    const panel = document.getElementById(button.getAttribute('aria-controls'));
    button.prepend(panel.querySelector('h3 svg').cloneNode(true));
    button.addEventListener('click', () => {
        document.querySelectorAll('.settings-rail nav button').forEach(item =>
            item.setAttribute('aria-pressed', String(item === button)));
        document.querySelectorAll('.settings-section').forEach(item => item.hidden = item !== panel);
        resetEditorSettingsButton.hidden = panel.id === 'themePanel';
    });
});

const themeName = document.getElementById('themeName');
const themeCopy = document.getElementById('themeCopy');
const themeExport = document.getElementById('themeExport');
const imageDim = document.getElementById('imageDim');
const removeImage = document.getElementById('removeImage');
const themeFile = document.getElementById('themeFile');
const imageFile = document.getElementById('imageFile');
const themePanel = document.getElementById('themePanel');

function updateThemeActions() {
    const changed = imageData !== appliedTheme.image || dimming !== appliedTheme.dim ||
        Object.keys(palette).some(key => palette[key] !== (appliedTheme.colors[key] || defaults[key]));
    const busy = savingColors || loadingLibrary;
    const invalid = !!themeFields.querySelector('[aria-invalid=true]');
    themeUndo.disabled = busy || (!changed && themeName.value === appliedTheme.name);
    themeSave.disabled = busy || invalid || !changed;
    themeCopy.disabled = busy || invalid || !themeName.value.trim();
    themeExport.disabled = busy || invalid;
    imageDim.disabled = removeImage.disabled = !imageData;
    const matches = colors => Object.keys(palette).every(key =>
        palette[key] === (colors[key] || defaults[key]).toLowerCase());
    const selected = selectedCopy && selectedCopy.image === imageData &&
        selectedCopy.dim === dimming && matches(selectedCopy.colors);
    for (const item of themePanel.querySelectorAll('[data-preset], [data-copy]')) {
        const isCurrent = item.dataset.preset
            ? !selected && !imageData && matches(presets[item.dataset.preset])
            : !!selected && item.dataset.copy === selectedCopy.name;
        item.dataset.selected = String(isCurrent);
        item.setAttribute('aria-pressed', String(isCurrent));
    }
}

function isLight(hex) {
    const [r, g, b] = hex.slice(1).match(/../g).map(channel => parseInt(channel, 16));
    return (r * 299 + g * 587 + b * 114) >= 150000;
}
function setColor(key, value) {
    if (key === 'shell') document.documentElement.style.setProperty('--scheme', isLight(value) ? 'light' : 'dark');
    palette[key] = value;
    document.documentElement.style.setProperty('--' + key, value);
}

function applyColors(colors) {
    for (const [key, {picker, hex}] of colorFields) {
        const value = validColor(colors[key]) ? colors[key].toLowerCase() : defaults[key];
        setColor(key, value);
        picker.value = hex.value = value;
        hex.removeAttribute('aria-invalid');
    }
    updateEditorTheme();
    updateThemeActions();
}

for (const [group, entries] of Object.entries(themeGroups)) {
    const heading = document.createElement('h4');
    heading.textContent = group;
    const grid = document.createElement('div');
    grid.className = 'swatches';
    themeFields.append(heading, grid);
    for (const [key, [label, fallback]] of Object.entries(entries)) {
        defaults[key] = fallback;
        const field = document.createElement('div');
        field.className = 'swatch';
        const picker = document.createElement('input');
        picker.type = 'color';
        picker.setAttribute('aria-label', label);
        const hex = document.createElement('input');
        hex.type = 'text';
        hex.maxLength = 7;
        hex.spellcheck = false;
        hex.setAttribute('aria-label', label + ' hex');
        hex.title = 'Six-digit hex color, e.g. #303030';
        colorFields.set(key, { picker, hex });
        function preview(value) {
            if (!validColor(value)) {
                hex.setAttribute('aria-invalid', 'true');
            } else {
                hex.removeAttribute('aria-invalid');
                picker.value = value;
                setColor(key, value.toLowerCase());
                if (Object.values(editorColors).includes(key) || Object.values(syntaxColors).includes(key)) {
                    scheduleEditorTheme();
                }
            }
            updateThemeActions();
        }
        picker.addEventListener('input', () => preview(hex.value = picker.value));
        hex.addEventListener('input', () => preview(hex.value));
        hex.addEventListener('blur', () => {
            hex.value = palette[key];
            hex.removeAttribute('aria-invalid');
            updateThemeActions();
        });
        field.append(picker, label, hex);
        grid.appendChild(field);
    }
}
function makePreset(colors) {
    return {
        sidebar: colors.surface, popup: colors.card, line: colors.button, console: colors.editor,
        currentLine: colors.shell, selection: colors.active, cursor: colors.accent,
        numbers: colors.muted, code: colors.text, comment: colors.muted,
        functionName: colors.accent, operators: colors.text, ...colors
    };
}
const presets = {
    Dark: {},
    Light: makePreset({
        shell:'#f3efe7', surface:'#faf7f1', card:'#fffdf8', sidebar:'#efebe2',
        editor:'#fbf8f2', console:'#f4f0e8', popup:'#fffdf9', line:'#ddd5c8',
        text:'#2a2622', muted:'#6b6259', code:'#2b2621',
        button:'#e8e1d6', hover:'#ddd4c7', active:'#e3d9cb', selection:'#d9cdb9',
        accent:'#a34e3e', accentText:'#fff9f3', cursor:'#a34e3e',
        currentLine:'#f1eadf', numbers:'#9a8f82',
        keyword:'#8a3b3b', string:'#4f6b47', comment:'#80776a', number:'#9a5a1f',
        functionName:'#2f5d82', global:'#2d6a70', types:'#5e6a34', parameter:'#7d4b36',
        constants:'#9b3e3f', operators:'#5a5148',
        success:'#3f7a4f', warning:'#8a5c12', error:'#b23b45'
    }),
    Tidepool: makePreset({
        shell:'#0d1a1c', surface:'#102123', card:'#152b2e', sidebar:'#0e1c1f',
        editor:'#112426', console:'#0c191b', popup:'#163033', line:'#224043',
        text:'#d9ebe8', muted:'#8fb0ac', code:'#d4e7e3',
        button:'#1b3538', hover:'#244549', active:'#23494c', selection:'#2f5c60',
        accent:'#f2926b', accentText:'#1b0e08', cursor:'#ffab88',
        currentLine:'#183135', numbers:'#648486',
        keyword:'#e79fbe', string:'#a8d39a', comment:'#6b8b88', number:'#f0b37c',
        functionName:'#8fd3d8', global:'#f09d7a', types:'#7fd0b8', parameter:'#cfe0d6',
        constants:'#e98f8f', operators:'#a6c9c4',
        success:'#86d5a4', warning:'#ecc27f', error:'#f08b8b'
    }),
    Velvet: makePreset({
        shell:'#17111c', surface:'#1c1422', card:'#251a2d', sidebar:'#191220',
        editor:'#1d1524', console:'#151019', popup:'#281c31', line:'#3a2b46',
        text:'#ede4f2', muted:'#ae9db8', code:'#e8deee',
        button:'#2f2239', hover:'#3d2d4a', active:'#3b2b46', selection:'#513c62',
        accent:'#e8c07a', accentText:'#20150a', cursor:'#f0cc8a',
        currentLine:'#271d31', numbers:'#7d6a8a',
        keyword:'#e39ac9', string:'#b8cf9c', comment:'#857592', number:'#e9b47e',
        functionName:'#c9a7f0', global:'#8fd1cd', types:'#d3a6db', parameter:'#e6d4c2',
        constants:'#f2b089', operators:'#c1aecb',
        success:'#9fd6a6', warning:'#e9c581', error:'#f0939f'
    }),
    Lamplight: makePreset({
        shell:'#1a1410', surface:'#211915', card:'#2b211b', sidebar:'#1c1511',
        editor:'#231b16', console:'#19130f', popup:'#2e231c', line:'#423329',
        text:'#f0e4d4', muted:'#b39d89', code:'#eadcc9',
        button:'#352920', hover:'#46372b', active:'#43352a', selection:'#5a4533',
        accent:'#f0c070', accentText:'#241607', cursor:'#f6cd86',
        currentLine:'#2d231c', numbers:'#8a735f',
        keyword:'#d79a7a', string:'#b4c891', comment:'#8a7765', number:'#f2c27a',
        functionName:'#e7c48e', global:'#9fc7b8', types:'#c7b58a', parameter:'#e6d0b3',
        constants:'#f0a875', operators:'#cbb49c',
        success:'#a9cf9c', warning:'#f0c47a', error:'#ec9684'
    }),
    Rosewater: makePreset({
        shell:'#f5eef1', surface:'#fdf9fb', card:'#fffbfd', sidebar:'#f1e8ed',
        editor:'#fffcfd', console:'#f7f0f3', popup:'#fffbfd', line:'#e5d6de',
        text:'#2f2530', muted:'#756472', code:'#2f2530',
        button:'#eee1e8', hover:'#e4d2dc', active:'#e9d7e2', selection:'#e3c9da',
        accent:'#9a4c78', accentText:'#fff8fc', cursor:'#9a4c78',
        currentLine:'#f6ebf1', numbers:'#9c8795',
        keyword:'#7c4b9e', string:'#4e7461', comment:'#85727f', number:'#9c5b2e',
        functionName:'#3e6590', global:'#2f7078', types:'#6c4f9a', parameter:'#8a4f66',
        constants:'#a34a55', operators:'#655466',
        success:'#3f7a5e', warning:'#8a5c18', error:'#b23b55'
    })
};
// Legacy built-in palettes are upgraded once when loaded.
const legacyPalettes = [
    { names: ['Capsule', 'Dark'], colors: { shell: '#303030', editor: '#242424', accent: '#e2e2e2', keyword: '#c586c0' }, target: 'Dark' },
    { names: ['Dark'], colors: { shell: '#18191d', editor: '#1e2028', accent: '#7aa2f7', keyword: '#c49bfa' }, target: 'Dark' },
    { names: ['Inkwell'], colors: { shell: '#101218', editor: '#151923', accent: '#e2a86c', keyword: '#d790b8' }, target: 'Dark' },
    { names: ['Light'], colors: { shell: '#eef0f4', editor: '#ffffff', accent: '#274fa8', keyword: '#87349b' }, target: 'Light' },
    { names: ['Light'], colors: { shell: '#f2f4f8', editor: '#ffffff', accent: '#3b63c4', keyword: '#8a3aa8' }, target: 'Light' },
    { names: ['Porcelain'], colors: { shell: '#f3efe7', editor: '#fbf8f2', accent: '#a34e3e', keyword: '#8e3b73' }, target: 'Light' },
    { names: ['Slate'], colors: { shell: '#161b24', editor: '#19212e', accent: '#6fb3ff', keyword: '#8fb8ff' }, target: 'Tidepool' },
    { names: ['Forest'], colors: { shell: '#121915', editor: '#17211b', accent: '#8fd0a0', keyword: '#c7a6e8' }, target: 'Lamplight' },
    { names: ['Ember'], colors: { shell: '#1a1614', editor: '#211c19', accent: '#e9a66b', keyword: '#e48d7b' }, target: 'Velvet' },
    { names: ['Mono'], colors: { shell: '#141414', editor: '#1a1a1a', accent: '#d0d0d0', keyword: '#cfcfcf' }, target: 'Dark' },
    { names: ['Christmas'], colors: { shell: '#12372e', editor: '#0b211c', accent: '#ffda81', keyword: '#ff8894' }, target: 'Dark' },
    { names: ['Halloween'], colors: { shell: '#281e32', editor: '#120f17', accent: '#ff9a38', keyword: '#cf99ff' }, target: 'Tidepool' },
    { names: ['Easter'], colors: { shell: '#eee6fb', editor: '#fffef9', accent: '#7341a1', keyword: '#a03269' }, target: 'Light' },
    { names: ['Terminal'], colors: { shell: '#0d160f', editor: '#050906', accent: '#77fb87', keyword: '#7dff93' }, target: 'Lamplight' }
];
const legacyEmptyTargets = { Capsule: 'Dark', Dark: 'Dark', Inkwell: 'Dark' };

function pickThemePage(id) {
    for (const button of themePanel.querySelectorAll('.theme-tabs [aria-controls]')) {
        const target = button.getAttribute('aria-controls');
        button.setAttribute('aria-pressed', String(target === id));
        document.getElementById(target).hidden = target !== id;
    }
    themePanel.querySelector('.theme-preview').hidden = id === 'themeLibrary';
}
for (const tab of themePanel.querySelectorAll('.theme-tabs [aria-controls]')) {
    tab.addEventListener('click', () => pickThemePage(tab.getAttribute('aria-controls')));
}
pickThemePage('themeLibrary');

function displayImage(image, dim) {
    imageData = image;
    dimming = dim;
    imageDim.value = dim;
    setRangeProgress(imageDim);
    document.getElementById('dimValue').value = dim + '%';
    const root = document.documentElement;
    root.classList.toggle('with-wallpaper', !!image);
    if (image) root.style.setProperty('--wallpaper', 'url("' + image + '")');
    else root.style.removeProperty('--wallpaper');
    root.style.setProperty('--image-opacity', String(1 - dim / 100));
}
function previewEntry(entry, fromLibrary = false) {
    selectedCopy = fromLibrary ? entry : null;
    themeName.value = entry.name;
    displayImage(entry.image || '', entry.dim ?? 70);
    applyColors(entry.colors);
}
function currentEntry() {
    return { version: 1, name: themeName.value.trim() || 'My theme',
        colors: {...palette}, image: imageData, dim: dimming };
}
function presetButton(name, colors) {
    const button = document.createElement('button');
    const dots = document.createElement('span');
    dots.className = 'preset-dots';
    for (const key of ['surface','editor','accent','keyword']) {
        const dot = document.createElement('i');
        dot.style.background = colors[key] || defaults[key];
        dots.appendChild(dot);
    }
    button.dataset.preset = name;
    button.append(dots, name);
    button.addEventListener('click', () => previewEntry({name, colors}));
    return button;
}
for (const [name, colors] of Object.entries(presets)) {
    document.getElementById('presetList').appendChild(presetButton(name, colors));
}

async function themeTask(action, message) {
    if (savingColors || loadingLibrary) return;
    savingColors = true;
    themePanel.inert = true;
    updateThemeActions();
    try {
        await action();
    } catch (error) {
        console.error('Theme action failed', error);
        notify('error', message);
    } finally {
        savingColors = false;
        themePanel.inert = false;
        updateThemeActions();
    }
}
function drawLibrary() {
    const list = document.getElementById('savedList');
    list.textContent = libraryNames.length ? '' : 'Name your theme below and choose Save as to keep a copy.';
    for (const name of libraryNames) {
        const row = document.createElement('div');
        row.className = 'library-row';
        const load = document.createElement('button');
        load.textContent = name;
        load.dataset.copy = name;
        load.addEventListener('click', () => themeTask(async () => {
            previewEntry(await window.pywebview.api.GetTheme(name), true);
        }, 'Could not open this theme.'));
        const remove = document.createElement('button');
        remove.textContent = 'Delete';
        remove.setAttribute('aria-label', 'Delete ' + name);
        remove.addEventListener('click', async () => {
            const choice = await showFileConfirmation('Delete “' + name + '”?',
                'This removes the saved copy. Your applied theme will stay in place.',
                [{value:'cancel',label:'Cancel'}, {value:'delete',label:'Delete'}]);
            if (choice !== 'delete') return;
            themeTask(async () => {
                await window.pywebview.api.DeleteTheme(name);
                if (selectedCopy?.name === name) selectedCopy = null;
                libraryNames = libraryNames.filter(item => item !== name);
                drawLibrary();
            }, 'Could not delete the saved theme.');
        });
        row.append(load, remove);
        list.appendChild(row);
    }
}
themeName.addEventListener('input', updateThemeActions);
themeUndo.addEventListener('click', () => previewEntry(appliedTheme));
themeSave.addEventListener('click', () => themeTask(async () => {
    const entry = currentEntry();
    await window.pywebview.api.SaveTheme(entry);
    appliedTheme = entry;
    themeName.value = entry.name;
    notify('success', 'Theme applied.');
}, 'Could not apply the theme. Your preview is still available.'));
themeCopy.addEventListener('click', () => themeTask(async () => {
    const entry = currentEntry();
    const result = await window.pywebview.api.SaveTheme(entry, true);
    if (result === 'exists') {
        const choice = await showFileConfirmation('Replace “' + entry.name + '”?',
            'The previous colors and background in this saved copy will be replaced.',
            [{value:'cancel',label:'Cancel'}, {value:'overwrite',label:'Replace'}]);
        if (choice !== 'overwrite') return;
        await window.pywebview.api.SaveTheme(entry, true, true);
    }
    selectedCopy = entry;
    libraryNames = (await window.pywebview.api.GetTheme()).names;
    drawLibrary();
    notify('success', 'Saved to My themes. Choose Apply to use this theme on startup.');
}, 'Could not save this copy. Check the theme name and try again.'));
themeExport.addEventListener('click', () => themeTask(async () => {
    const result = await window.pywebview.api.ExportTheme(currentEntry());
    if (result === 'exists') notify('warning', 'That file already exists. Choose a new filename.');
    if (result === 'saved') notify('success', 'Theme exported.');
}, 'Could not export the theme. Try another folder.'));

async function checkImage(url) {
    const image = new Image();
    image.src = url;
    await image.decode();
    if (!image.naturalWidth || image.naturalWidth * image.naturalHeight > 40000000) throw Error('Image dimensions');
    return image;
}
async function readBackground(file) {
    if (file.size > 10 * 1024 * 1024 || !['image/png','image/jpeg','image/webp'].includes(file.type)) {
        throw Error('Image format or size');
    }
    const url = URL.createObjectURL(file);
    try {
        const image = await checkImage(url);
        const canvas = document.createElement('canvas');
        const scale = Math.min(1, 1920 / image.naturalWidth, 1080 / image.naturalHeight);
        canvas.width = Math.max(1, Math.round(image.naturalWidth * scale));
        canvas.height = Math.max(1, Math.round(image.naturalHeight * scale));
        canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height);
        const data = canvas.toDataURL('image/webp', .88);
        return data.length <= 4194304 ? data : canvas.toDataURL('image/jpeg', .82);
    } finally {
        URL.revokeObjectURL(url);
    }
}
async function importEntry(file) {
    if (file.size > 5 * 1024 * 1024) throw Error('File too large');
    const data = JSON.parse(await file.text());
    if (!data || typeof data !== 'object' || Array.isArray(data)) throw Error('Invalid theme');
    const entry = 'colors' in data ? data : {colors:data};
    const name = entry.name ?? file.name.replace(/\.json$/i, '').slice(0, 40);
    if (typeof name !== 'string' || !name.trim() || name.length > 40 || (entry.version ?? 1) !== 1 ||
        !entry.colors || typeof entry.colors !== 'object' || Array.isArray(entry.colors)) throw Error('Invalid theme fields');
    for (const [key, value] of Object.entries(entry.colors)) {
        if (!colorFields.has(key) || typeof value !== 'string' || !validColor(value)) throw Error('Invalid theme color');
    }
    const dim = entry.dim ?? 70;
    const image = entry.image ?? '';
    if (!Number.isInteger(dim) || dim < 0 || dim > 100 || typeof image !== 'string') throw Error('Invalid background');
    if (image) {
        if (image.length > 4194304 || !/^data:image\/(png|jpeg|webp);base64,[a-zA-Z0-9+/]+={0,2}$/.test(image)) {
            throw Error('Expected embedded image');
        }
        const bytes = atob(image.slice(image.indexOf(',') + 1, image.indexOf(',') + 17));
        const format = image.slice(11, image.indexOf(';'));
        const signatures = {png:'\x89PNG\r\n\x1a\n', jpeg:'\xff\xd8\xff', webp:'RIFF'};
        if (!bytes.startsWith(signatures[format]) || (format === 'webp' && bytes.slice(8) !== 'WEBP')) {
            throw Error('Image format mismatch');
        }
        await checkImage(image);
    }
    return {name:name.trim(), colors:entry.colors, image, dim};
}
document.getElementById('themeImport').addEventListener('click', () => themeFile.click());
themeFile.addEventListener('change', () => {
    const file = themeFile.files[0];
    themeFile.value = '';
    if (file) themeTask(async () => {
        previewEntry(await importEntry(file));
        pickThemePage('themeLibrary');
        notify('success', 'Imported for preview. Choose Save as to keep a copy.');
    }, 'Choose a valid theme JSON file under 5 MB.');
});
document.getElementById('chooseImage').addEventListener('click', () => imageFile.click());
imageFile.addEventListener('change', () => {
    const file = imageFile.files[0];
    imageFile.value = '';
    if (file) themeTask(async () => {
        displayImage(await readBackground(file), dimming);
        updateEditorTheme();
    }, 'Choose a PNG, JPEG or WebP image up to 10 MB and 40 megapixels.');
});
imageDim.addEventListener('input', () => {
    dimming = Number(imageDim.value);
    setRangeProgress(imageDim);
    document.getElementById('dimValue').value = dimming + '%';
    document.documentElement.style.setProperty('--image-opacity', String(1 - dimming / 100));
    updateThemeActions();
});
removeImage.addEventListener('click', () => {
    displayImage('', 70);
    updateEditorTheme();
    updateThemeActions();
});

previewEntry(appliedTheme);
drawLibrary();
themePanel.inert = true;
window.addEventListener('pywebviewready', async () => {
    try {
        const library = await window.pywebview.api.GetTheme();
        appliedTheme = library.active;
        // Upgrade old built-in palettes once; user-saved library themes are untouched.
        const legacyMatch = legacyPalettes.find(item => item.names.includes(appliedTheme.name) &&
            Object.entries(item.colors).every(([key, color]) =>
                String(appliedTheme.colors[key] || '').toLowerCase() === color));
        const emptyTarget = !Object.keys(appliedTheme.colors || {}).length && legacyEmptyTargets[appliedTheme.name];
        const upgradeTarget = legacyMatch ? legacyMatch.target : emptyTarget;
        if (upgradeTarget && !appliedTheme.image && (legacyMatch || upgradeTarget !== appliedTheme.name)) {
            appliedTheme = { version: 1, name: upgradeTarget, colors: {...presets[upgradeTarget]}, image: '', dim: 70 };
            try { await window.pywebview.api.SaveTheme(appliedTheme); } catch (error) {}
        }
        libraryNames = library.names;
        previewEntry(appliedTheme);
        drawLibrary();
    } catch (error) {
        notify('error', 'Could not load saved themes.');
    } finally {
        loadingLibrary = false;
        themePanel.inert = false;
        updateThemeActions();
    }
});

require.config({ paths: { 'vs': new URL('monaco', document.baseURI).href.replace(/\/$/, '') } });

require(['vs/editor/editor.main'], function() {
    const baseTheme = {
        base: 'vs-dark',
        inherit: true,
        rules: [
            { "token": "keyword", "foreground": "C586C0" },
            { "token": "constants", "foreground": "4FC1FF" },
            { "token": "global", "foreground": "569CD6" },
            { "token": "operator", "foreground": "B0C4DE" },
            { "token": "variable.language.self", "foreground": "4EC9B0" },
            { "token": "comment", "foreground": "608B4E" },
            { "token": "string", "foreground": "CE9178" },
            { "token": "number", "foreground": "B5CEA8" },
            { "token": "number.float", "foreground": "B5CEA8" },
            { "token": "number.hex", "foreground": "B5CEA8" },
            { "token": "number.binary", "foreground": "B5CEA8" },
            { "token": "delimiter", "foreground": "569CD6" },
            { "token": "delimiter.bracket", "foreground": "569CD6" },
            { "token": "delimiter.array", "foreground": "569CD6" },
            { "token": "delimiter.parenthesis", "foreground": "569CD6" },
            { "token": "operator.special", "foreground": "007ACC" },
            { "token": "variable.parameter.function", "foreground": "9CDCFE" },
            { "token": "entity.name.function", "foreground": "DCDCAA" },
            { "token": "support.function", "foreground": "569CD6" },
            { "token": "support.type", "foreground": "4EC9B0" },
            { "token": "function.call", "foreground": "DCDCAA" },
            { "token": "class.name", "foreground": "4EC9B0" },
            { "token": "type.annotation", "foreground": "569CD6" },
            { "token": "template.literal", "foreground": "CE9178" },
            { "token": "modifier", "foreground": "B0C4DE" },
            { "token": "annotation", "foreground": "FFA500" },
            { "token": "variable.other.constant", "foreground": "B0C4DE" },
            { "token": "variable.property", "foreground": "9CDCFE" },
            { "token": "variable.other.enummember.lua", "foreground": "4EC9B0" },
            { "token": "support.function.library", "foreground": "569CD6" },
            { "token": "keyword.control.export", "foreground": "C586C0" },
            { "token": "storage.type", "foreground": "C586C0" },
            { "token": "entity.name.type.alias", "foreground": "4EC9B0" },
            { "token": "punctuation.definition.typeparameters", "foreground": "569CD6" },
            { "token": "punctuation.definition.block", "foreground": "569CD6" },
            { "token": "punctuation.separator.table", "foreground": "569CD6" },
            { "token": "punctuation.definition.parameters", "foreground": "569CD6" },
            { "token": "variable.parameter.variadic", "foreground": "B0C4DE" },
            { "token": "keyword.operator.type.annotation", "foreground": "B0C4DE" },
            { "token": "operator.type", "foreground": "FF0000" },
            { "token": "punctuation", "foreground": "569CD6" },
            { "token": "error", "foreground": "FF0000" },
            { "token": "", "foreground": "B0C4DE" }
        ],
        colors: {
            'editor.background': '#242424',
            'editor.lineHighlightBackground': '#292929',
        }
    };
    updateEditorTheme = () => {
        const colors = {...baseTheme.colors};
        for (const [key, name] of Object.entries(editorColors)) colors[key] = palette[name];
        colors['scrollbarSlider.background'] = palette.muted + '70';
        colors['scrollbarSlider.hoverBackground'] = palette.muted + 'A0';
        colors['scrollbarSlider.activeBackground'] = palette.muted + 'C0';
        colors['scrollbar.shadow'] = '#00000000';
        colors['editorOverviewRuler.border'] = '#00000000';
        colors['editorOverviewRuler.background'] = palette.editor;
        colors['minimap.background'] = palette.editor;
        colors['minimapSlider.background'] = '#00000000';
        colors['minimapSlider.hoverBackground'] = palette.muted + '18';
        colors['minimapSlider.activeBackground'] = palette.muted + '30';
        if (imageData) {
            colors['minimap.background'] = palette.editor;
            colors['editorGutter.background'] = '#00000000';
            colors['editor.lineHighlightBackground'] = palette.currentLine + '88';
        }
        const rules = baseTheme.rules.map(rule => {
            const name = rule.token === "" ? "code" : syntaxColors[rule.foreground];
            return name ? {...rule, foreground: palette[name].slice(1)} : rule;
        });
        monaco.editor.defineTheme('pysploit', {...baseTheme, base: isLight(palette.editor) ? 'vs' : 'vs-dark', colors, rules});
    };
    updateEditorTheme();
    monaco.languages.register({
        id: 'lua',
        extensions: ['.lua'],
        aliases: ['Lua', 'lua'],
    });

    monaco.languages.registerCompletionItemProvider('lua', {
        triggerCharacters: ['.', ':', '"', "'"],
        provideCompletionItems: function(model, position) {
            const word = model.getWordUntilPosition(position);
            const range = {
                startLineNumber: position.lineNumber,
                endLineNumber: position.lineNumber,
                startColumn: word.startColumn,
                endColumn: word.endColumn
            };
            const lineText = model.getValueInRange({
                startLineNumber: position.lineNumber,
                startColumn: 1,
                endLineNumber: position.lineNumber,
                endColumn: position.column
            });
            const typedPrefix = (word.word || '').toLowerCase();
            const suggestions = [];
            const seen = new Set();
            const kinds = monaco.languages.CompletionItemKind;
            const kindMap = {
                keyword: kinds.Keyword,
                constant: kinds.Constant,
                function: kinds.Function,
                method: kinds.Method,
                module: kinds.Module,
                class: kinds.Class,
                variable: kinds.Variable,
                property: kinds.Property,
                event: kinds.Event,
                enum: kinds.Enum,
                enumMember: kinds.EnumMember,
                snippet: kinds.Snippet,
                text: kinds.Text
            };
            const kindFor = name => kindMap[name] || kinds.Text;

            function addSuggestion(label, kind, options) {
                const extra = options || {};
                const insertText = extra.insertText || label;
                const key = label + '|' + kind + '|' + insertText;
                if (seen.has(key)) return;
                seen.add(key);
                const item = {
                    label: label,
                    kind: kind,
                    insertText: insertText,
                    range: range
                };
                if (extra.snippet) {
                    item.insertTextRules = monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet;
                }
                if (extra.detail) item.detail = extra.detail;
                if (extra.documentation) {
                    item.documentation = typeof extra.documentation === 'string'
                        ? { value: extra.documentation }
                        : extra.documentation;
                }
                if (extra.sortText) item.sortText = extra.sortText;
                suggestions.push(item);
            }

            function addMembers(typeName) {
                if (typeName === 'Enum') {
                    for (const name of Object.keys(autocompleteEnums)) {
                        addSuggestion(name, kindFor('enum'), { detail: 'Roblox enum' });
                    }
                    return;
                }
                const enumItems = autocompleteEnums[typeName];
                if (enumItems) {
                    for (const item of enumItems) {
                        const meta = autocompleteMeta['Enum.' + typeName + '.' + item];
                        addSuggestion(item, kindFor('enumMember'), {
                            detail: meta ? meta.detail : 'Enum.' + typeName,
                            documentation: meta && meta.doc
                        });
                    }
                    return;
                }
                const members = autocompleteData[typeName] || [];
                for (const member of members) {
                    const meta = autocompleteMeta[typeName + '.' + member];
                    const callable = meta && meta.callable;
                    const isSignal = Boolean(meta && !callable && (meta.detail === 'RBXScriptSignal' || meta.detail === 'WebSocketSignal'));
                    addSuggestion(member, kindFor(isSignal ? 'event' : callable ? 'method' : 'property'), {
                        detail: meta ? meta.detail : typeName,
                        documentation: meta && meta.doc,
                        sortText: (callable ? '1' : '2') + member.toLowerCase()
                    });
                }
            }

            const enumItemMatch = lineText.match(/\bEnum\s*\.\s*([A-Za-z_][A-Za-z0-9_]*)\s*\.\s*[A-Za-z0-9_]*$/);
            if (enumItemMatch) {
                addMembers(enumItemMatch[1]);
                return { suggestions: suggestions };
            }
            if (/\bEnum\s*\.\s*[A-Za-z0-9_]*$/.test(lineText)) {
                addMembers('Enum');
                return { suggestions: suggestions };
            }
            const serviceArgMatch = lineText.match(/(?:^|[^A-Za-z0-9_])GetService\s*\(\s*(["'])([A-Za-z0-9_]*)$/);
            if (serviceArgMatch) {
                const servicePrefix = (serviceArgMatch[2] || '').toLowerCase();
                const serviceNames = Array.from(autocompleteServices.keys()).sort((a, b) => {
                    const aOrder = preferredServiceOrder.has(a) ? preferredServiceOrder.get(a) : 10000;
                    const bOrder = preferredServiceOrder.has(b) ? preferredServiceOrder.get(b) : 10000;
                    return aOrder - bOrder || a.localeCompare(b);
                });
                for (const name of serviceNames) {
                    if (servicePrefix && !name.toLowerCase().startsWith(servicePrefix)) continue;
                    const info = autocompleteServices.get(name);
                    const order = preferredServiceOrder.has(name) ? preferredServiceOrder.get(name) : 10000;
                    addSuggestion(name, kindFor('class'), {
                        detail: 'Roblox service',
                        documentation: serviceDocumentation(name, info),
                        sortText: (order < 10000 ? '0' : '1') + String(order).padStart(4, '0') + name.toLowerCase()
                    });
                }
                return { suggestions: suggestions };
            }
            let openQuote = '';
            for (let index = 0; index < lineText.length; index++) {
                const char = lineText[index];
                if (openQuote) {
                    if (char === '\\') { index++; continue; }
                    if (char === openQuote) openQuote = '';
                } else if (char === '"' || char === "'") {
                    openQuote = char;
                } else if (char === '-' && lineText[index + 1] === '-') {
                    break;
                }
            }
            if (openQuote) return { suggestions: suggestions };
            const chainExpression = expressionBeforeCursor(lineText);
            if (chainExpression) {
                const source = model.getValueInRange({
                    startLineNumber: 1,
                    startColumn: 1,
                    endLineNumber: position.lineNumber,
                    endColumn: position.column
                });
                const typeName = resolveExpressionType(chainExpression, model, source, 0, new Set());
                if (typeName) addMembers(typeName);
                if (typeName === 'Model' && expressionIsCharacter(chainExpression, model, source, 0, new Set())) {
                    for (const [name, childType] of Object.entries(characterChildTypes)) {
                        addSuggestion(name, kindFor('property'), {
                            detail: childType,
                            documentation: classDocumentation(childType, 'character.' + name),
                            sortText: '0' + name.toLowerCase()
                        });
                    }
                }
                return { suggestions: suggestions };
            }

            const localSource = model.getValueInRange({
                startLineNumber: 1,
                startColumn: 1,
                endLineNumber: position.lineNumber,
                endColumn: position.column
            });
            for (const symbol of collectLocalSymbols(localSource).values()) {
                if (typedPrefix && !symbol.name.toLowerCase().startsWith(typedPrefix)) continue;
                addSuggestion(symbol.name, kindFor(symbol.kind), {
                    detail: symbol.detail,
                    documentation: symbol.doc,
                    sortText: '0' + symbol.name.toLowerCase()
                });
            }

            for (const keyword of luaKeywords) {
                if (snippetLabels.has(keyword)) continue;
                addSuggestion(keyword, kindFor('keyword'), {
                    detail: 'Lua keyword',
                    sortText: '2' + keyword
                });
            }
            for (const constant of luaConstants) {
                addSuggestion(constant, kindFor('constant'), {
                    detail: 'Lua constant',
                    sortText: '2' + constant
                });
            }
            for (const snippet of completionSnippets) {
                addSuggestion(snippet.label, kindFor(snippet.kind), {
                    insertText: snippet.insertText,
                    snippet: true,
                    detail: snippet.detail,
                    sortText: '3' + snippet.label
                });
            }
            for (const [name, info] of autocompleteGlobals) {
                const matchesPrefix = typedPrefix && name.toLowerCase().startsWith(typedPrefix);
                addSuggestion(name, kindFor(info.kind), {
                    detail: info.detail,
                    documentation: info.doc,
                    sortText: (matchesPrefix ? '0' : '1') + name.toLowerCase()
                });
            }
            return { suggestions: suggestions };
        }
    });
    monaco.languages.registerHoverProvider('lua', {
        provideHover: function(model, position) {
            const word = model.getWordAtPosition(position);
            if (!word) return null;
            const lineBefore = model.getValueInRange({
                startLineNumber: position.lineNumber,
                startColumn: 1,
                endLineNumber: position.lineNumber,
                endColumn: word.startColumn
            });
            let meta = null;
            const enumMatch = lineBefore.match(/\bEnum\s*\.\s*([A-Za-z_][A-Za-z0-9_]*)\s*\.\s*$/);
            if (enumMatch) {
                meta = autocompleteMeta['Enum.' + enumMatch[1] + '.' + word.word];
            } else {
                const chainExpression = expressionBeforeCursor(lineBefore);
                let typeName = null;
                if (chainExpression) {
                    const source = model.getValueInRange({
                        startLineNumber: 1,
                        startColumn: 1,
                        endLineNumber: position.lineNumber,
                        endColumn: word.startColumn
                    });
                    typeName = resolveExpressionType(chainExpression, model, source, 0, new Set());
                }
                if (typeName) {
                    meta = autocompleteMeta[typeName + '.' + word.word];
                } else if (!chainExpression) {
                    const info = autocompleteGlobals.get(word.word);
                    if (info && info.doc) meta = info;
                }
            }
            if (!meta || !meta.doc) return null;
            return {
                range: new monaco.Range(position.lineNumber, word.startColumn, position.lineNumber, word.endColumn),
                contents: [{ value: meta.doc }]
            };
        }
    });
    monaco.languages.setMonarchTokensProvider('lua', {
        keywords: 'and break continue do else elseif end for function if in local not or repeat return then until while next'.split(' '),
        constants: 'true false nil'.split(' '),
        brackets: [
            { token: 'delimiter.bracket', open: '{', close: '}' },
            { token: 'delimiter.array', open: '[', close: ']' },
            { token: 'delimiter.parenthesis', open: '(', close: ')' },
        ],
        globals: [
            'print', 'error', 'warn', 'require', 'game', 'assert',

            'rawset', 'rawget', 'rawequal',

            'getupvalue', 'debug.getupvalue',
            'getconstant', 'debug.getconstant',
            'setstack', 'debug.setstack',
            'getproto', 'debug.getproto',
            'getstack', 'debug.getstack',
            'getfunctionname', 'debug.getfunctionname',
            'profilebegin', 'debug.profilebegin',
            'getprotos', 'debug.getprotos',
            'traceback', 'debug.traceback',
            'getconstants', 'debug.getconstants',
            'getinfo', 'debug.getinfo',
            'setupvalue', 'debug.setupvalue',
            'setconstant', 'debug.setconstant',
            'profileend', 'debug.profileend',
            'getupvalues', 'debug.getupvalues',

            'table',
            'pack', 'table.pack',
            'move', 'table.move',
            'insert', 'table.insert',
            'getn', 'table.getn',
            'foreachi', 'table.foreachi',
            'maxn', 'table.maxn',
            'foreach', 'table.foreach',
            'concat', 'table.concat',
            'unpack', 'table.unpack',
            'find', 'table.find',
            'create', 'table.create',
            'sort', 'table.sort',
            'remove', 'table.remove',

            'bit32',
            'bit32.band',
            'bit32.extract',
            'bit32.bor',
            'bit32.bnot',
            'bit32.arshift',
            'bit32.rshift',
            'bit32.rrotate',
            'bit32.replace',
            'bit32.lshift',
            'bit32.lrotate',
            'bit32.btest',
            'bit32.bxor',

            'math',
            'math.log',
            'math.ldexp',
            'math.rad',
            'math.cosh',
            'math.random',
            'math.frexp',
            'math.tanh',
            'math.floor',
            'math.max',
            'math.sqrt',
            'math.modf',
            'math.huge',
            'math.pow',
            'math.atan',
            'math.tan',
            'math.cos',
            'math.sign',
            'math.clamp',
            'math.log10',
            'math.noise',
            'math.acos',
            'math.abs',
            'math.pi',
            'math.sinh',
            'math.asin',
            'math.min',
            'math.deg',
            'math.fmod',
            'math.randomseed',
            'math.atan2',
            'math.ceil',
            'math.sin',
            'math.exp',

            'string',
            'string.sub',
            'string.split',
            'string.upper',
            'string.len',
            'string.find',
            'string.match',
            'string.char',
            'string.rep',
            'string.gmatch',
            'string.reverse',
            'string.byte',
            'string.format',
            'string.gsub',
            'string.lower',
            ...executorGlobalFunctions.map(entry => entry[0]),
            'Drawing', 'MessageBox', 'Regex', 'WebSocket', 'websocket', 'http', 'base64', 'crypt',

        ],
        operators: [
            '+', '-', '*', '/', '%', '^', '#', '=',
            '..', '...', '+=', '-=', '*=', '/=', '..='
        ],
        special_operators: [
            '==', '~=', '<=', '>=', '<', '>', '->'
        ],

        symbols: /[=><!~?:&|+\-*\/\^%\#\.]+/,
        escapes: /\\(?:[abfnrtv\\"']|x[0-9A-Fa-f]{1,4}|u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8})/,
        tokenizer: {
            root: [
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*[\.:][a-zA-Z_][a-zA-Z0-9_]*)(\<.+\>)(\())/, '', '@function_decl'],
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*[\.:][a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*)(\<.+\>)(\())/, '', '@function_decl'],
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                [/(?=(function)(\())/, '', '@function_decl'],

                [/(?<![^.]\.|:)\b(self)\b/, 'variable.language.self'],
                [/(?<![^.]\.|:)\b(workspace|game|script|plugin|shared|_G|_VERSION|math\.(pi|huge))\b|(?<![.])\.{3}(?!\.)/, 'constant.language'],
                [/(?<![^.]\.|:)\b(assert|collectgarbage|error|getfenv|getmetatable|ipairs|loadstring|next|pairs|pcall|print|rawequal|rawget|rawset|require|select|setfenv|setmetatable|tonumber|tostring|type|unpack|xpcall|typeof|wait|delay|settings|elapsedTime|tick|time|warn|spawn|newproxy|UserSettings)\b(?=\s*(?:[({\"']|\[\[))/, 'support.function'],
                [/(?<![^.]\.|:)\b(coroutine\.(create|resume|running|status|wrap|yield|isyieldable)|string\.(byte|char|dump|find|format|gmatch|gsub|len|lower|match|rep|reverse|sub|upper|split|packsize|pack|unpack)|table\.(concat|insert|maxn|remove|sort|create|find|foreach|foreachi|getn|move|pack|unpack|clear)|math\.(abs|acos|asin|atan2?|ceil|cosh?|deg|exp|floor|fmod|frexp|ldexp|log|log10|max|min|modf|pow|rad|random|randomseed|tointeger|type|ult|noise|clamp|sign|sinh?|sqrt|tanh?|round)|io\.(close|flush|input|lines|open|output|popen|read|tmpfile|type|write)|os\.(clock|date|difftime|execute|exit|getenv|remove|rename|setlocale|time|tmpname)|package\.(cpath|loaded|loadlib|path|preload|seeall)|debug\.(debug|[gs]etfenv|[gs]ethook|getinfo|[gs]etlocal|[gs]etmetatable|getregistry|[gs]etupvalue|traceback|profileend|profilebegin)|utf8\.(char|codes|codepoint|len|offset|graphemes|charpattern|nfcnormalize|nfdnormalize)|bit32\.(arshift|band|bnot|bor|btest|bxor|extract|lrotate|lshift|replace|rrotate|rshift))\b(?=\s*(?:[({\"']|\[\[))/, 'support.function.library'],
                [/\b(Axes|BrickColor|CFrame|Color3|ColorSequence|ColorSequenceKeypoint|DateTime|DockWidgetPluginGuiInfo|Faces|Instance|NumberRange|NumberSequence|NumberSequenceKeypoint|PathWaypoint|PhysicalProperties|Random|Ray|RaycastParams|Rect|Region3|Region3int16|TweenInfo|UDim|UDim2|Vector2|Vector2int16|Vector3|Vector3int16|Drawing|PD|task)\b/, 'support.type'],
                [/\b(local)\b/, 'keyword.local'],
                [/\b(and|break|continue|do|else|elseif|end|for|function|if|in|local|not|or|repeat|return|then|until|while|next)\b/, 'keyword'],

                [/\b([a-zA-Z_][a-zA-Z0-9_]*)\b(?=\s*(?:[({\"']|\[\[))/, 'entity.name.function'],
                [/\b([A-Z_][A-Z0-9_]*)\b/, 'variable.other.constant'],

                [/(Enum)(\.)(\w*)(\.)(\w*)/, ['variable.other.enummember.lua', '', 'variable.other.enummember.lua', '', 'variable.other.enummember.lua']],
                [/(Enum)(\.)(\w*)/, ['variable.other.enummember.lua', '', 'variable.other.enummember.lua']],

                [/(?=\b(export|type)\b\s*[a-zA-Z_])/, '', '@type_decl'],

                [/[a-zA-Z_]\w*/, {
                    cases: {
                        '@keywords': { token: 'keyword.$0' },
                        '@constants': { token: 'constants.$0' },
                        '@globals': { token: 'global' },
                        '@default': 'identifier'
                    }
                }],

                { include: '@whitespace' },

                [/(?=(\.+[a-zA-Z_][a-zA-Z0-9_]*))(?!(\.+[a-zA-Z_][a-zA-Z0-9_]*)\()/, '', '@index'],


                [/\[([=]*)\[/, 'delimiter.longstring', '@longstring.$1'],
                [/[{}()\[\]]/, '@brackets'],
                [/@symbols/, {
                    cases: {
                        '@operators': 'operator',
                        '@special_operators': 'operator.special',
                        '@default': ''
                    }
                }],
                [/\d*\.\d+([eE][\-+]?\d+)?/, 'number.float'],
                [/0[xX][0-9a-fA-F_]*[0-9a-fA-F]/, 'number.hex'],
                [/0[bB][0-9a-fA-F_]*[0-9a-fA-F]/, 'number.binary'],
                [/\d+?/, 'number'],

                [/[;,.]/, 'delimiter'],

                [/"([^"\\]|\\.)*$/, 'string.invalid'],
                [/'([^'\\]|\\.)*$/, 'string.invalid'],
                [/"/, 'string.delimeter', '@string."'],
                [/'/, 'string.delimeter', '@string.\''],
            ],


            index: [
                [/\.[^a-zA-Z_]/, '', '@pop'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.property', '@pop'],
            ],

            type_decl: [
                [/\s*export\s+/, 'keyword.control.export'],
                [/\s*type\s+/, 'storage.type'],
                [/\b[a-zA-Z_][a-zA-Z0-9_]*\b\s*/, 'entity.name.type.alias'],
                [/\</, 'punctuation.definition.typeparameters', '@type_group'],
                [/\s*=\s*{/, '@rematch', '@table_type_elements_popall'],
                [/./, '', '@pop'],
            ],
            table_type_elements_popall: [
                [/(\s*=\s*)({)/, ['keyword.operator', 'punctuation.definition.block']],

                [/"([^"\\]|\\.)*$/, 'string.invalid'],
                [/'([^'\\]|\\.)*$/, 'string.invalid'],
                [/"/, 'string.delimeter', '@string."'],
                [/'/, 'string.delimeter', '@string.\''],

                [/[\[\]]/, 'punctuation.definition.block'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.object.property'],
                [/{/, 'punctuation.definition.block', '@table_type_elements'],

                [/: |\?: /, 'keyword.operator.typedef.annotation', '@type_name'],
                [/[,\;]/, 'punctuation.separator.table'],

                [/}/, 'punctuation.definition.block', '@popall'],
                { include: '@whitespace' },
            ],
            table_type_elements: [
                [/"([^"\\]|\\.)*$/, 'string.invalid'],
                [/'([^'\\]|\\.)*$/, 'string.invalid'],
                [/"/, 'string.delimeter', '@string."'],
                [/'/, 'string.delimeter', '@string.\''],

                [/[\[\]]/, 'punctuation.definition.block'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.object.property'],
                [/[\<\>]/, 'punctuation.definition.typeparameters'],
                [/{/, 'punctuation.definition.block', '@table_type_elements'],

                [/: |\?: /, 'keyword.operator.typedef.annotation', '@type_name'],
                [/[,\;]/, 'punctuation.separator.table'],

                [/}/, 'punctuation.definition.block', '@pop'],
                { include: '@whitespace' },
            ],


            function_decl: [
                [/function/, 'keyword.control'],
                [/(\s+[a-zA-Z_][a-zA-Z0-9_]*)([\.:])([a-zA-Z_][a-zA-Z0-9_]*\s*)/, ['entity.name.function', 'punctuation.separator.parameter', 'entity.name.function']],
                [/\s+[a-zA-Z_][a-zA-Z0-9_]*\s*/, 'entity.name.function'],
                [/\</, 'punctuation.definition.typeparameters', '@type_group'],
                [/\(/, 'punctuation.definition.parameters', '@function_params'],
                [/\)/, 'punctuation.definition.parameters', '@pop'],
            ],
            type_operators: [
                [/(\~|\-\>)/, 'operator.type'],
                [/[&|?]/, 'punctuation.definition.parameters'],
                [/\.\.\./, 'variable.parameter.variadic'],
            ],
            type_group: [
                [/[([]/, 'punctuation.definition.parameters', '@type_group'],
                [/[{]/, 'punctuation.definition.block', '@table_type_elements'],
                [/[\<]/, 'punctuation.definition.typeparameters', '@type_group'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'support.type'],
                { include: '@type_operators' },
                [/,/, 'punctuation'],
                [/[>]/, 'punctuation.definition.typeparameters', '@pop'],
                [/[)\]}]/, 'punctuation.definition.parameters', '@pop'],
            ],
            type_name: [
                [/\[,/, 'punctuation.definition.parameters', '@pop'],
                [/(\(|\[[^\,])/, 'punctuation.definition.parameters', '@type_group'],
                [/[{]/, 'punctuation.definition.block', '@table_type_elements'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'support.type'],
                [/[\<\>]/, 'punctuation.definition.typeparameters'],
                { include: '@type_operators' },
                [/(?=[)\]},;])/, 'punctuation.definition.parameters', '@pop'],
            ],
            function_params: [
                [/[([\]]/, 'punctuation.definition.parameters'],
                [/\.\.\./, 'variable.parameter.variadic'],
                [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.parameter.function'],
                [/: |\?: /, 'keyword.operator.type.annotation', '@type_name'],
                [/,/, 'punctuation.separator.arguments'],
                [/(?=\))/, '', '@pop'],
            ],

            whitespace: [
                [/[ \t\r\n]+/, ''],
                [/--\[([=]*)\[/, 'comment', '@comment.$1'],
                [/--.*$/, 'comment'],
            ],
            comment: [
                [/(?=(\@\w+)((\[\w+\])?\s*)[\{])/, '', '@comment_highlight'],
                [/(\@)(\w+\s*)/, ['operator', 'comment.highlight.descriptor']],
                [/\t+\# \w.+/, 'comment.highlight.title'],
                [/\]([=]*)\]/, {
                    cases: {
                        '$1==$S2': { token: 'comment', next: '@pop' },
                        '@default': 'comment'
                    }
                }],
                [/./, 'comment'],
            ],
            comment_highlight: [
                [/(\@)(\w+\s*)/, ['operator', 'comment.highlight.descriptor']],
                [/(\[)(\w+)(\]\s*)/, ['comment.delimiter.modifier', 'comment.highlight.modifier', 'comment.delimiter.modifier']],
                [/\{/, 'punctuation.definition.parameters', '@type_group'],
                [/(([^\t]| )[a-z][a-zA-Z0-9_]*)/, 'comment.highlight.name', '@pop'],
                [/./, '@rematch', '@pop'],
            ],
            longstring: [
                [/[^\]]+/, 'longstring'],
                [/\]([=]*)\]/, {
                    cases: {
                        '$1==$S2': { token: 'delimiter.longstring', next: '@pop' },
                        '@default': 'delimiter.longstring'
                    }
                }],
                [/./, 'longstring']
            ],
            string: [
                [/[^\\"']+/, 'string'],
                [/@escapes/, 'string.escape'],
                [/\\./, 'string.escape.invalid'],
                [/["']/, {
                    cases: {
                        '$#==$S2': { token: 'string.delimeter', next: '@pop' },
                        '@default': 'string'
                    }
                }]
            ],
        }
    });

    monaco.languages.setLanguageConfiguration('lua', {
        comments: {
            lineComment: '--',
            blockComment: ['--[[', ']]']
        },
        brackets: [
            ['{', '}'],
            ['[', ']'],
            ['(', ')']
        ],
        autoClosingPairs: [
            { open: '(', close: ')' },
            { open: '[', close: ']' },
            { open: '{', close: '}' },
            { open: '"', close: '"', notIn: ['string'] },
            { open: "'", close: "'", notIn: ['string'] },
            { open: 'function', close: 'end' },
            { open: 'do', close: 'end' },
            { open: 'if', close: 'end' },
            { open: 'repeat', close: 'until' }
        ],
        surroundingPairs: [
            { open: '{', close: '}' },
            { open: '[', close: ']' },
            { open: '(', close: ')' },
            { open: '"', close: '"' },
            { open: '\'', close: '\'' }
        ],
        folding: {
            markers: {
                start: new RegExp("^\\s*//\\s*(?:(?:#?region\\b)|(?:<editor-fold\\b))"),
                end: new RegExp("^\\s*//\\s*(?:(?:#?endregion\\b)|(?:</editor-fold>))")
            }
        }
    });
    newTabButton.addEventListener('click', () => createTab());
    resolveEditorReady();
});


function markTabsDirty() {
    tabsDirty = true;
    tabsRevision++;
}

function revealTab(tab) {
    if (!tab) return;
    const left = tab.offsetLeft;
    const right = left + tab.offsetWidth;
    const viewportLeft = tabsContainer.scrollLeft;
    const viewportWidth = tabsContainer.clientWidth;
    if (left - 4 < viewportLeft) {
        tabsContainer.scrollLeft = Math.max(0, left - 4);
    } else if (right + 4 > viewportLeft + viewportWidth) {
        tabsContainer.scrollLeft = right + 4 - viewportWidth;
    }
}

function isTabUnsaved(editorId) {
    const model = editors[editorId];
    const state = editorSaveStates[editorId];
    return !!model && (!state || state.version === null || model.getAlternativeVersionId() !== state.version);
}

function updateTabUnsaved(editorId) {
    const tab = tabElements[editorId];
    const state = editorSaveStates[editorId];
    if (!tab || !state) return;
    const dirty = isTabUnsaved(editorId);
    state.dirty = dirty;
    tab.classList.toggle('unsaved', dirty);
    const span = tab.querySelector('span');
    const info = editorFiles[editorId];
    const name = span ? span.textContent : (info ? info.name : 'Untitled Tab');
    tab.title = name + (dirty ? ' — Unsaved changes' : '');
    tab.setAttribute('aria-label', name + (dirty ? ', unsaved changes' : ''));
}

function tabFileName(root, name) {
    return root === 'scripts' ? name.replace(/\.lua$/, '') : name;
}

function associatedTabIds(root, name) {
    const normalized = tabFileName(root, name);
    return Object.keys(editorFiles).filter(id => {
        const info = editorFiles[id];
        return info.associated && info.root === root && info.name === normalized;
    });
}

const luauMarkerOwner = 'luau-lsp';
const luauAnalysisStates = new Map();
let luauGlobalsCache = null;
let luauAnalysisWarningLogged = false;

function invalidateLuauGlobals() {
    luauGlobalsCache = null;
}

function luauGlobalDefinitions() {
    if (luauGlobalsCache) return luauGlobalsCache;
    const reserved = new Set([...luaKeywords, ...luaConstants]);
    const globals = [];
    for (const [name, info] of autocompleteGlobals) {
        if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(name) || reserved.has(name)) continue;
        globals.push({ name: name, callable: info.kind === 'function' });
    }
    luauGlobalsCache = globals;
    return globals;
}

function luauAnalysisState(model) {
    let state = luauAnalysisStates.get(model);
    if (!state) {
        state = { timer: null, sequence: 0, disposed: false };
        luauAnalysisStates.set(model, state);
    }
    return state;
}

function scheduleLuauAnalysis(model, delay = 350) {
    if (!model) return;
    const state = luauAnalysisState(model);
    if (state.disposed) return;
    if (state.timer !== null) clearTimeout(state.timer);
    state.timer = setTimeout(() => {
        state.timer = null;
        runLuauAnalysis(model);
    }, delay);
}

function refreshLuauAnalysis() {
    if (typeof monaco === 'undefined' || !monaco.editor) return;
    Object.keys(editors).forEach(id => scheduleLuauAnalysis(editors[id], 0));
}

function disposeLuauAnalysis(model) {
    if (!model) return;
    const state = luauAnalysisStates.get(model);
    if (state) {
        if (state.timer !== null) clearTimeout(state.timer);
        state.timer = null;
        state.sequence++;
        state.disposed = true;
        luauAnalysisStates.delete(model);
    }
    try {
        monaco.editor.setModelMarkers(model, luauMarkerOwner, []);
    } catch (error) {}
}

function runLuauAnalysis(model) {
    if (!model || !window.pywebview || !window.pywebview.api || typeof window.pywebview.api.AnalyzeLuau !== 'function') return;
    const state = luauAnalysisState(model);
    if (state.disposed) return;
    const source = model.getValue();
    const sequence = ++state.sequence;
    if (!source.trim()) {
        monaco.editor.setModelMarkers(model, luauMarkerOwner, []);
        return;
    }
    let request;
    try {
        request = window.pywebview.api.AnalyzeLuau(source, luauGlobalDefinitions());
    } catch (error) {
        request = Promise.reject(error);
    }
    Promise.resolve(request).then(raw => {
        if (state.disposed || sequence !== state.sequence) return;
        let result = raw;
        if (typeof raw === 'string') {
            try {
                result = JSON.parse(raw);
            } catch (error) {
                return;
            }
        }
        if (!result || !Array.isArray(result.diagnostics)) return;
        const lineCount = model.getLineCount();
        const markers = [];
        for (const diagnostic of result.diagnostics) {
            if (!diagnostic) continue;
            const line = Math.max(1, Math.min(lineCount, Number(diagnostic.line) || 1));
            const maxColumn = model.getLineMaxColumn(line);
            const start = Math.max(1, Math.min(maxColumn, Number(diagnostic.column) || 1));
            let end = Math.max(start, Number(diagnostic.endColumn) || (start + 1));
            end = Math.min(maxColumn, end);
            if (end === start && start < maxColumn) end = start + 1;
            markers.push({
                severity: diagnostic.severity === 'error' ? monaco.MarkerSeverity.Error : monaco.MarkerSeverity.Warning,
                startLineNumber: line,
                startColumn: start,
                endLineNumber: line,
                endColumn: end,
                message: String(diagnostic.message || diagnostic.code || 'Luau diagnostic'),
                code: diagnostic.code ? String(diagnostic.code) : undefined,
                source: result.engine === 'luau-compile' ? 'luau' : 'luau-lsp'
            });
        }
        monaco.editor.setModelMarkers(model, luauMarkerOwner, markers);
        if (result.pending && !state.disposed && sequence === state.sequence && state.timer === null) {
            state.timer = setTimeout(() => {
                state.timer = null;
                runLuauAnalysis(model);
            }, 1500);
        }
    }).catch(error => {
        if (state.disposed || sequence !== state.sequence) return;
        if (!luauAnalysisWarningLogged) {
            luauAnalysisWarningLogged = true;
            console.warn('Luau analysis failed:', error);
        }
    });
}

function createTab(fileName, fileContent, source, saved = !!fileName, restoreDuplicate = false, untitledName = null) {
    if (typeof monaco === 'undefined') {
        return editorReady.then(() => createTab(fileName, fileContent, source, saved, restoreDuplicate, untitledName));
    }
    const root = source === 'workspace' ? 'workspace' : 'scripts';
    const associated = typeof fileName === 'string' && fileName.length > 0;
    const customUntitled = !associated && typeof untitledName === 'string' && untitledName.trim().length > 0;
    const displayName = associated ? tabFileName(root, fileName) : (customUntitled ? untitledName.trim() : 'Untitled Tab');
    if (associated && !restoreDuplicate) {
        const existingId = editorKeys[root + ':' + displayName];
        if (existingId && editors.hasOwnProperty(existingId)) {
            switchTab(existingId);
            return existingId;
        }
    }
    const editorId = 'editor-' + (++currentEditorId);

    const tab = document.createElement('div');
    tab.setAttribute('data-editor-id', editorId);
    tab.className = 'tab';
    tab.innerHTML = `
        <svg draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/></svg>
        <span></span>
        <svg draggable="false" class="close-tab" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
    `;
    tab.querySelector('span').textContent = displayName;
    tabsContainer.appendChild(tab);
    tabElements[editorId] = tab;

    if (!sharedEditor) {
        sharedEditor = monaco.editor.create(editorContainer, {
            model: null,
            theme: 'pysploit',
            useShadowDOM: false,
            smoothScrolling: true,
            cursorBlinking: "smooth",
            cursorSmoothCaretAnimation: true,
            dimension: { width: editorContainer.clientWidth, height: editorContainer.clientHeight },
            scrollBeyondLastLine: true,
            hideCursorInOverviewRuler: true,
            overviewRulerBorder: false,
            overviewRulerLanes: 0,
            scrollBeyondLastColumn: 0,
            scrollbar: {
                vertical: 'hidden',
                horizontal: 'hidden',
                verticalScrollbarSize: 0,
                horizontalScrollbarSize: 0,
                verticalSliderSize: 0,
                horizontalSliderSize: 0,
                useShadows: false,
                alwaysConsumeMouseWheel: false
            },
            padding: { top: 10, bottom: 10 },
            minimap: { enabled: true, showSlider: 'always' },
            quickSuggestions: editorSuggestionsEnabled,
            suggestOnTriggerCharacters: editorSuggestionsEnabled,
            wordBasedSuggestions: editorSuggestionsEnabled,
            acceptSuggestionOnEnter: editorSuggestionsEnabled ? 'on' : 'off',
            tabCompletion: editorSuggestionsEnabled ? 'on' : 'off',
            snippetSuggestions: 'top'
        });
        registerEditorActions(sharedEditor);
        keepSuggestionDetailsAligned(sharedEditor);
    }
    const model = monaco.editor.createModel(
        typeof fileContent === 'string' ? fileContent : `print("BetterIncognito-V3 On Top!")`,
        'lua'
    );
    editors[editorId] = model;
    editorFiles[editorId] = { name: displayName, root: root, associated: associated };
    if (associated) editorKeys[root + ':' + displayName] = editorId;
    editorSaveStates[editorId] = { version: associated && saved ? model.getAlternativeVersionId() : null };
    editorSubscriptions[editorId] = model.onDidChangeContent(() => {
        markTabsDirty();
        updateTabUnsaved(editorId);
        scheduleLuauAnalysis(model);
    });
    updateTabUnsaved(editorId);
    markTabsDirty();

    tab.addEventListener('click', () => switchTab(editorId));
    tab.querySelector('.close-tab').addEventListener('click', (e) => {
        e.stopPropagation();
        requestCloseTab(editorId, tab);
    });

    switchTab(editorId);
    scheduleLuauAnalysis(model, 50);
    return editorId;
}

function switchTab(editorId) {
    const nextModel = editors[editorId];
    if (!nextModel || !sharedEditor) {
        console.log(`Editor ID ${editorId} does not exist.`);
        return;
    }
    if (activeEditorId === editorId) return;
    if (activeEditorId !== null && editors[activeEditorId]) {
        editorViews[activeEditorId] = sharedEditor.saveViewState();
    }
    if (activeTabElement !== tabElements[editorId]) {
        if (activeTabElement) activeTabElement.classList.remove('active');
        const nextTab = tabElements[editorId];
        if (nextTab) {
            nextTab.classList.add('active');
            activeTabElement = nextTab;
        }
    }

    sharedEditor.setModel(nextModel);
    if (editorViews[editorId]) sharedEditor.restoreViewState(editorViews[editorId]);
    activeEditorId = editorId;
    revealTab(tabElements[editorId]);
    layoutActiveEditor();
}

function deleteTab(editorId, tab) {
    const editorInstance = editors[editorId];
    if (!editorInstance) {
        tab.remove();
        return;
    }
    const fileInfo = editorFiles[editorId];
    if (fileInfo) {
        const key = fileInfo.root + ':' + fileInfo.name;
        const ownedKey = fileInfo.associated && editorKeys[key] === editorId;
        if (ownedKey) {
            delete editorKeys[key];
        }
        delete editorFiles[editorId];
        if (ownedKey) {
            const replacement = associatedTabIds(fileInfo.root, fileInfo.name)[0];
            if (replacement) editorKeys[key] = replacement;
        }
    }

    const wasActive = activeEditorId === editorId;
    const nextTab = tab.nextElementSibling || tab.previousElementSibling;
    if (wasActive) sharedEditor.setModel(null);
    if (editorSubscriptions[editorId]) editorSubscriptions[editorId].dispose();
    disposeLuauAnalysis(editorInstance);
    editorInstance.dispose();
    delete editors[editorId];
    delete editorViews[editorId];
    delete editorSubscriptions[editorId];
    delete editorSaveStates[editorId];
    delete tabElements[editorId];
    if (activeTabInput && tab.contains(activeTabInput)) activeTabInput = null;
    tab.remove();
    if (activeEditorId === editorId) activeEditorId = null;
    if (activeTabElement === tab) activeTabElement = null;
    markTabsDirty();

    if (Object.keys(editors).length === 0) {
        createTab();
        sharedEditor.focus();
    } else if (wasActive) {
        switchTab(nextTab ? nextTab.getAttribute('data-editor-id') : Object.keys(editors)[0]);
    }
}

function toggleWindowResize(arg) {
    resizeState = arg;
}

async function requestCloseTab(editorId, tab = tabElements[editorId]) {
    const model = editors[editorId];
    if (!model || !tab || closingTabs.has(editorId)) return false;
    closingTabs.add(editorId);
    try {
        if (isTabUnsaved(editorId)) {
            switchTab(editorId);
            const name = tab.querySelector('span').textContent;
            const choice = await confirmUnsavedTab(name);
            if (choice === 'cancel') return false;
            if (choice === 'save') {
                if (!await saveTab(editorId)) return false;
                if (editors[editorId] !== model) return false;
                if (isTabUnsaved(editorId)) {
                    notify('info', 'There are newer unsaved changes. The tab was kept open.');
                    return false;
                }
            } else if (choice !== 'discard') {
                return false;
            }
        }
        if (editors[editorId] !== model) return false;
        deleteTab(editorId, tab);
        return true;
    } finally {
        closingTabs.delete(editorId);
    }
}

let closingOthers = false;

async function closeOtherTabs(editorId) {
    if (closingOthers || !editors[editorId]) return false;
    closingOthers = true;
    try {
        for (const id of Object.keys(editors)) {
            if (id === editorId || !editors[id]) continue;
            if (!await requestCloseTab(id, tabElements[id])) return false;
        }
        switchTab(editorId);
        return true;
    } finally {
        closingOthers = false;
    }
}

function cycleTabs(direction) {
    const ids = Object.keys(editors);
    if (ids.length < 2) return;
    const current = ids.indexOf(activeEditorId);
    const next = ((current < 0 ? 0 : current) + direction + ids.length) % ids.length;
    switchTab(ids[next]);
}

const fileSaveQueues = new Map();
let fileSavePipeline = Promise.resolve();
const deletingFiles = new Set();
const pendingFileRoots = new Set();
let activeFileInput = null;
let activeTabInput = null;
let fileContextMenu = null;
let fileContextOrigin = null;
let activeFileConfirmation = null;

function refreshFileSource(root, force = false) {
    pendingFileRoots.delete(root);
    if (root === 'workspace') {
        if (force) workspaceSignature = null;
        return fetchWorkspace();
    }
    if (force) scriptsSignature = '';
    return fetchScripts();
}

function bindSavedTab(editorId, model, root, diskName, content, version) {
    if (editors[editorId] !== model) return;
    const previous = editorFiles[editorId];
    const name = tabFileName(root, diskName);
    const oldKey = previous.root + ':' + previous.name;
    if (previous.associated && editorKeys[oldKey] === editorId) delete editorKeys[oldKey];
    editorFiles[editorId] = { name: name, root: root, associated: true };
    if (previous.associated && (previous.name !== name || previous.root !== root)) {
        const replacement = associatedTabIds(previous.root, previous.name)[0];
        if (replacement) editorKeys[oldKey] = replacement;
    }
    editorKeys[root + ':' + name] = editorId;
    const tab = tabElements[editorId];
    const span = tab && tab.querySelector('span');
    if (span) span.textContent = name;
    editorSaveStates[editorId].version = version;
    editorSaveStates[editorId].dirty = undefined;
    updateTabUnsaved(editorId);
    for (const otherId of associatedTabIds(root, name)) {
        if (otherId === editorId) continue;
        const other = editors[otherId];
        editorSaveStates[otherId].version = other.getValue() === content ? other.getAlternativeVersionId() : null;
        updateTabUnsaved(otherId);
    }
    markTabsDirty();
}

async function saveTab(editorId = activeEditorId, quiet = false) {
    const model = editors[editorId];
    if (!model) return false;
    model.pushStackElement();
    const content = model.getValue();
    const version = model.getAlternativeVersionId();
    const task = fileSavePipeline.catch(() => {}).then(async () => {
        if (editors[editorId] !== model) return null;
        const info = editorFiles[editorId];
        const diskName = info.root === 'scripts' && !/\.(lua|luau|txt)$/.test(info.name) ? info.name + '.lua' : info.name;
        if (deletingFiles.has(info.root + ':' + diskName)) return null;
        const sharedTarget = associatedTabIds(info.root, info.name).some(id => id !== editorId);
        const mode = info.associated && !sharedTarget ? 'update' : 'create';
        let result = JSON.parse(await pywebview.api.SaveTabFile(info.name, content, info.root, mode));
        if (result.status === 'conflict') {
            const choice = await confirmSaveConflict(result.name);
            if (choice === 'cancel') return null;
            if (deletingFiles.has(info.root + ':' + diskName)) return null;
            result = JSON.parse(await pywebview.api.SaveTabFile(info.name, content, info.root, choice));
        }
        if (result.status !== 'saved') throw new Error('The file was not saved');
        bindSavedTab(editorId, model, info.root, result.name, content, version);
        return { name: result.name, root: info.root };
    });
    fileSavePipeline = task;
    fileSaveQueues.set(editorId, task);
    try {
        const result = await task;
        if (!result) return false;
        if (!quiet) {
            notify('success', `Saved ${result.name}.`);
            refreshFileSource(result.root);
        }
        return true;
    } catch (error) {
        console.error('Error saving file:', error);
        notify('error', "Couldn't save your file. Please try again.");
        return false;
    } finally {
        if (fileSaveQueues.get(editorId) === task) fileSaveQueues.delete(editorId);
    }
}

async function saveAllTabs() {
    const ids = Object.keys(editors);
    if (!ids.length) return false;
    try {
        for (const id of ids) {
            if (!await saveTab(id, true)) return false;
        }
        if (Object.keys(editors).some(isTabUnsaved)) {
            notify('info', 'Some tabs still have unsaved changes.');
            return false;
        }
        notify('success', 'Saved all open files.');
        return true;
    } finally {
        fetchScripts();
        fetchWorkspace();
    }
}

function showFileConfirmation(titleText, descriptionText, choices) {
    if (activeFileConfirmation) return Promise.resolve('cancel');
    closeFileContextMenu();
    return new Promise(resolve => {
        const origin = document.activeElement;
        const dialog = document.createElement('dialog');
        dialog.className = 'file-confirm-dialog';
        dialog.tabIndex = -1;
        dialog.setAttribute('role', 'alertdialog');
        dialog.setAttribute('aria-labelledby', 'file-confirm-title');
        dialog.setAttribute('aria-describedby', 'file-confirm-description');
        const body = document.createElement('div');
        body.className = 'file-confirm-body';
        const title = document.createElement('h2');
        title.id = 'file-confirm-title';
        title.className = 'file-confirm-title';
        title.textContent = titleText;
        const description = document.createElement('p');
        description.id = 'file-confirm-description';
        description.className = 'file-confirm-description';
        description.textContent = descriptionText;
        body.appendChild(menuIcon(choices.some(choice => choice.value === "delete") ? "Delete" : "Save"));
        body.appendChild(title);
        body.appendChild(description);
        const actions = document.createElement('div');
        actions.className = 'file-confirm-actions';
        const buttons = choices.map(choice => {
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'file-confirm-' + choice.value;
            button.textContent = choice.label;
            actions.appendChild(button);
            return button;
        });
        dialog.appendChild(body);
        dialog.appendChild(actions);
        let settled = false;
        const finish = accepted => {
            if (settled) return;
            settled = true;
            activeFileConfirmation = null;
            if (dialog.open) dialog.close();
            dialog.remove();
            if (origin && origin.isConnected) origin.focus({ preventScroll: true });
            resolve(accepted);
        };
        activeFileConfirmation = { cancel: () => finish('cancel') };
        buttons.forEach((button, index) => {
            button.addEventListener('click', () => finish(choices[index].value));
        });
        dialog.addEventListener('cancel', event => {
            event.preventDefault();
            finish('cancel');
        });
        dialog.addEventListener('close', () => finish('cancel'));
        dialog.addEventListener('click', event => {
            if (event.target !== dialog) return;
            const bounds = dialog.getBoundingClientRect();
            if (event.clientX < bounds.left || event.clientX > bounds.right ||
                event.clientY < bounds.top || event.clientY > bounds.bottom) finish('cancel');
        });
        document.body.appendChild(dialog);
        try {
            dialog.showModal();
            dialog.focus({ preventScroll: true });
        } catch (error) {
            console.error('Error opening confirmation:', error);
            finish('cancel');
            notify('error', "Couldn't open the confirmation. No action was taken.");
        }
    });
}

function confirmDeleteFile(name) {
    return showFileConfirmation(
        `Delete "${name}"?`,
        'This permanently removes the file and closes its open tab.',
        [{ value: 'cancel', label: 'Cancel' }, { value: 'delete', label: 'Delete' }]
    ).then(choice => choice === 'delete');
}

function confirmSaveConflict(name) {
    return showFileConfirmation(
        `"${name}" already exists`,
        'Overwrite the existing file, or keep both using a numbered filename?',
        [{ value: 'cancel', label: 'Cancel' }, { value: 'unique', label: 'Keep Both' }, { value: 'overwrite', label: 'Overwrite' }]
    );
}

function confirmUnsavedTab(name) {
    return showFileConfirmation(
        `Save changes to "${name}"?`,
        'This tab has unsaved changes. Save them before closing, or discard them.',
        [{ value: 'cancel', label: 'Cancel' }, { value: 'discard', label: 'Discard' }, { value: 'save', label: 'Save' }]
    );
}

async function deleteStoredFile(file, root) {
    const key = root + ':' + file.name;
    if (deletingFiles.has(key)) return false;
    deletingFiles.add(key);
    const name = root === 'scripts' ? file.name.replace(/\.lua$/, '') : file.name;
    try {
        if (!await confirmDeleteFile(file.name)) return false;
        await fileSavePipeline.catch(() => {});
        await pywebview.api.DeleteStoredFile(file.name, root);
        for (const currentId of associatedTabIds(root, name)) {
            if (tabElements[currentId]) deleteTab(currentId, tabElements[currentId]);
        }
        refreshFileSource(root, true);
        notify('success', `Deleted ${file.name}.`);
        return true;
    } catch (error) {
        console.error('Error deleting file:', error);
        refreshFileSource(root, true);
        notify('error', "Couldn't delete that file. It may be in use or already removed.");
        return false;
    } finally {
        deletingFiles.delete(key);
    }
}

function renameAssociatedTabs(root, oldDiskName, newDiskName) {
    const oldName = tabFileName(root, oldDiskName);
    const newName = tabFileName(root, newDiskName);
    const oldKey = root + ':' + oldName;
    const newKey = root + ':' + newName;
    const matches = Object.keys(editorFiles).filter(id => {
        const info = editorFiles[id];
        return info.associated && info.root === root && info.name === oldName;
    });
    if (matches.includes(editorKeys[oldKey])) delete editorKeys[oldKey];
    for (const id of matches) {
        editorFiles[id].name = newName;
        const tab = tabElements[id];
        const span = tab && tab.querySelector('span');
        if (span) span.textContent = newName;
        updateTabUnsaved(id);
    }
    const others = associatedTabIds(root, newName);
    const preferred = matches.includes(activeEditorId) ? activeEditorId : (others[0] || null);
    if (preferred) editorKeys[newKey] = preferred;
    else delete editorKeys[newKey];
    markTabsDirty();
}

async function duplicateStoredFile(file, root) {
    try {
        const createdName = await pywebview.api.DuplicateStoredFile(file.name, root);
        refreshFileSource(root, true);
        notify('success', `Created ${createdName}.`);
        return true;
    } catch (error) {
        console.error('Error duplicating file:', error);
        notify('error', "Couldn't duplicate that file. Please try again.");
        return false;
    }
}

async function revealStoredFile(fileName, root) {
    try {
        await pywebview.api.RevealStoredFile(fileName || '', root);
    } catch (error) {
        console.error('Error opening Explorer:', error);
        notify('error', "Couldn't open that location in Explorer.");
    }
}

function beginRenameFile(file, root) {
    if (activeFileInput && activeFileInput.isConnected) {
        activeFileInput.focus();
        return;
    }
    const container = document.querySelector(root === 'workspace' ? '.workspace-files' : '.scripts-files');
    if (!container) return;
    const fileDiv = Array.from(container.querySelectorAll('.file')).find(row =>
        row.title === file.name || (row.querySelector('.file-name') && row.querySelector('.file-name').textContent === file.name)
    );
    const labelSpan = fileDiv && fileDiv.querySelector('.file-name');
    if (!fileDiv || !labelSpan) {
        notify('info', 'That file is no longer in the list.');
        return;
    }
    const input = document.createElement('input');
    input.type = 'text';
    input.className = 'file-name-input';
    input.value = file.name;
    input.setAttribute('aria-label', 'Rename file; Enter to confirm, Escape to cancel');
    labelSpan.replaceWith(input);
    activeFileInput = input;

    const slash = Math.max(input.value.lastIndexOf('/'), input.value.lastIndexOf('\\'));
    const dot = input.value.lastIndexOf('.');
    let mode = 'editing';

    const restore = () => {
        if (input.parentNode) input.replaceWith(labelSpan);
        if (activeFileInput === input) activeFileInput = null;
    };
    const cancel = () => {
        if (mode !== 'editing') return;
        mode = 'closed';
        restore();
        refreshFileSource(root, true);
    };
    const commit = async () => {
        if (mode !== 'editing') return;
        const nextName = input.value.trim();
        if (!nextName || nextName === file.name) {
            cancel();
            return;
        }
        mode = 'committing';
        input.disabled = true;
        try {
            const renamed = await pywebview.api.RenameStoredFile(file.name, nextName, root);
            mode = 'closed';
            renameAssociatedTabs(root, file.name, renamed);
            restore();
            labelSpan.textContent = renamed;
            fileDiv.title = renamed;
            refreshFileSource(root, true);
            notify('success', `Renamed to ${renamed}.`);
        } catch (error) {
            console.error('Error renaming file:', error);
            if (mode !== 'committing') return;
            mode = 'editing';
            input.disabled = false;
            input.focus();
            if (input.select) input.select();
            notify('error', "Couldn't rename that file. Check the name and make sure it doesn't already exist.");
        }
    };

    input.addEventListener('blur', () => {
        if (mode === 'editing') commit();
    });
    input.addEventListener('keydown', event => {
        if (event.isComposing || event.repeat) return;
        if (event.key === 'Escape') {
            event.preventDefault();
            event.stopPropagation();
            cancel();
            if (sharedEditor) sharedEditor.focus();
        } else if (event.key === 'Enter') {
            event.preventDefault();
            event.stopPropagation();
            commit();
        }
    });
    input.focus();
    const selectStart = slash >= 0 ? slash + 1 : 0;
    const rangeEnd = dot > selectStart ? dot : input.value.length;
    if (input.setSelectionRange) input.setSelectionRange(selectStart, rangeEnd);
}

function beginRenameTab(editorId, tab = tabElements[editorId]) {
    const info = editorFiles[editorId];
    const labelSpan = tab && tab.querySelector('span');
    if (!info || !tab || !labelSpan) {
        notify('info', 'That tab is no longer open.');
        return;
    }
    if (activeTabInput && activeTabInput.isConnected) {
        activeTabInput.focus();
        return;
    }
    if (activeFileInput && activeFileInput.isConnected) activeFileInput.blur();
    const oldDisplayName = info.name;
    const input = document.createElement('input');
    input.type = 'text';
    input.className = 'tab-name-input';
    input.value = oldDisplayName;
    input.setAttribute('aria-label', 'Rename tab; Enter to confirm, Escape to cancel');
    labelSpan.replaceWith(input);
    activeTabInput = input;
    const measure = document.createElement('canvas').getContext('2d');
    const fitInput = () => {
        const style = getComputedStyle(input);
        measure.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
        const textWidth = measure.measureText(input.value || ' ').width;
        input.style.width = Math.ceil(Math.min(150, Math.max(24, textWidth + 12))) + 'px';
    };
    input.addEventListener('input', fitInput);
    fitInput();

    const slash = Math.max(input.value.lastIndexOf('/'), input.value.lastIndexOf('\\'));
    const dot = input.value.lastIndexOf('.');
    let mode = 'editing';

    const restore = (name) => {
        if (input.parentNode) input.replaceWith(labelSpan);
        if (name !== undefined) labelSpan.textContent = name;
        if (activeTabInput === input) activeTabInput = null;
    };
    const cancel = () => {
        if (mode !== 'editing') return;
        mode = 'closed';
        restore();
        updateTabUnsaved(editorId);
    };
    const commit = async () => {
        if (mode !== 'editing') return;
        const nextName = input.value.trim();
        if (!nextName || nextName === oldDisplayName) {
            cancel();
            return;
        }
        const currentInfo = editorFiles[editorId];
        if (!currentInfo) {
            cancel();
            return;
        }
        const root = currentInfo.root;
        const keepFocus = document.activeElement === input;
        if (!currentInfo.associated) {
            mode = 'closed';
            currentInfo.name = nextName;
            restore(nextName);
            updateTabUnsaved(editorId);
            markTabsDirty();
            if (keepFocus && sharedEditor && activeEditorId === editorId) sharedEditor.focus();
            return;
        }
        mode = 'committing';
        input.disabled = true;
        const oldDiskName = root === 'scripts' && !/\.(lua|luau|txt)$/.test(oldDisplayName)
            ? oldDisplayName + '.lua'
            : oldDisplayName;
        try {
            const renamed = await pywebview.api.RenameStoredFile(oldDiskName, nextName, root);
            if (editorFiles[editorId] !== currentInfo) {
                refreshFileSource(root, true);
                return;
            }
            mode = 'closed';
            renameAssociatedTabs(root, oldDiskName, renamed);
            restore(tabFileName(root, renamed));
            updateTabUnsaved(editorId);
            refreshFileSource(root, true);
            notify('success', `Renamed to ${renamed}.`);
            if (keepFocus && sharedEditor && activeEditorId === editorId) sharedEditor.focus();
        } catch (error) {
            console.error('Error renaming tab:', error);
            if (mode !== 'committing') return;
            mode = 'editing';
            input.disabled = false;
            input.focus();
            if (input.select) input.select();
            notify('error', "Couldn't rename that file. Check the name and make sure it doesn't already exist.");
        }
    };

    input.addEventListener('blur', () => {
        if (mode === 'editing') commit();
    });
    input.addEventListener('keydown', event => {
        if (event.isComposing || event.repeat) return;
        if (event.key === 'Escape') {
            event.preventDefault();
            event.stopPropagation();
            cancel();
            if (sharedEditor) sharedEditor.focus();
        } else if (event.key === 'Enter') {
            event.preventDefault();
            event.stopPropagation();
            commit();
        }
    });
    input.focus();
    const selectStart = slash >= 0 ? slash + 1 : 0;
    const rangeEnd = dot > selectStart ? dot : input.value.length;
    if (input.setSelectionRange) input.setSelectionRange(selectStart, rangeEnd);
}

function onFilesChanged(root) {
    if (root !== 'scripts' && root !== 'workspace') return;
    pendingFileRoots.add(root);
    flushFileChanges();
}

function flushFileChanges() {
    if (document.hidden || activeNavigationView !== 0) return;
    for (const root of Array.from(pendingFileRoots)) {
        if (!document.querySelector(`.${root}-files .file-name-input`)) refreshFileSource(root);
    }
}

function keepSuggestionDetailsAligned(editor) {
    const root = editor.getContainerDomNode();
    if (!root) return;
    let frame = 0;
    const guardWheel = (node) => {
        if (!node || node.dataset.suggestionWheelGuarded === 'true') return;
        node.dataset.suggestionWheelGuarded = 'true';
        node.addEventListener('wheel', (event) => {
            event.stopPropagation();
            event.preventDefault();
        }, { passive: false });
    };
    const guardWidgets = () => {
        for (const selector of ['.suggest-widget', '.suggest-details-container']) {
            for (const node of root.querySelectorAll(selector)) guardWheel(node);
        }
    };
    const fixedContainingBlock = (element) => {
        for (let node = element.parentElement; node && node !== document.documentElement; node = node.parentElement) {
            const style = getComputedStyle(node);
            const contain = style.contain || '';
            const willChange = style.willChange || '';
            if (style.transform !== 'none' || style.perspective !== 'none' || style.filter !== 'none' ||
                style.backdropFilter !== 'none' || style.contentVisibility === 'auto' || style.contentVisibility === 'hidden' ||
                /(^|\s)(layout|paint|strict|content)(\s|$)/.test(contain) ||
                /(transform|perspective|filter|backdrop-filter|contain)/.test(willChange)) {
                return node;
            }
        }
        return null;
    };
    const align = () => {
        frame = 0;
        const widget = root.querySelector('.suggest-widget');
        const container = root.querySelector('.suggest-details-container');
        const details = container ? container.querySelector('.suggest-details') : null;
        if (!widget || !container || !details || details.classList.contains('no-docs')) return;
        const widgetBox = widget.getBoundingClientRect();
        const detailsBox = container.getBoundingClientRect();
        if (widgetBox.width <= 0 || widgetBox.height <= 0 || detailsBox.width <= 0 || detailsBox.height <= 0) return;
        const viewportWidth = document.documentElement.clientWidth || window.innerWidth;
        const viewportHeight = document.documentElement.clientHeight || window.innerHeight;
        const gap = 6;
        const edge = 8;
        const preferredWidth = 330;
        const rightSpace = viewportWidth - widgetBox.right - gap - edge;
        const leftSpace = widgetBox.left - gap - edge;
        let left;
        let width;
        if (rightSpace >= preferredWidth) {
            left = widgetBox.right + gap;
            width = preferredWidth;
        } else if (leftSpace >= preferredWidth) {
            width = preferredWidth;
            left = widgetBox.left - gap - width;
        } else if (rightSpace >= leftSpace) {
            width = Math.max(160, Math.min(preferredWidth, rightSpace));
            left = widgetBox.right + gap;
        } else {
            width = Math.max(160, Math.min(preferredWidth, leftSpace));
            left = widgetBox.left - gap - width;
        }
        const viewportLeft = Math.max(edge, Math.min(left, viewportWidth - edge - width));
        const viewportTop = Math.max(edge, Math.min(widgetBox.top, viewportHeight - edge - detailsBox.height));
        const block = fixedContainingBlock(container);
        let originLeft = 0;
        let originTop = 0;
        if (block) {
            const blockBox = block.getBoundingClientRect();
            originLeft = blockBox.left + block.clientLeft;
            originTop = blockBox.top + block.clientTop;
        }
        const next = {
            left: Math.round(viewportLeft - originLeft) + 'px',
            top: Math.round(viewportTop - originTop) + 'px',
            width: Math.round(width) + 'px'
        };
        for (const [property, value] of Object.entries(next)) {
            if (container.style.getPropertyValue(property) !== value || container.style.getPropertyPriority(property) !== 'important') {
                container.style.setProperty(property, value, 'important');
            }
        }
    };
    const schedule = () => {
        guardWidgets();
        if (frame) return;
        frame = requestAnimationFrame(align);
    };
    const observer = new MutationObserver(schedule);
    observer.observe(root, { subtree: true, childList: true, attributes: true, attributeFilter: ['style', 'class'] });
    guardWidgets();
    window.addEventListener('resize', schedule);
    editor.onDidScrollChange(schedule);
    editor.onDidLayoutChange(schedule);
}

function registerEditorActions(editor) {
    editor.addAction({
        id: 'betterincognito.save',
        label: 'Save File',
        keybindings: [monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS],
        contextMenuGroupId: '9_file',
        contextMenuOrder: 1,
        run: () => saveTab()
    });
    editor.addAction({
        id: 'betterincognito.saveAll',
        label: 'Save All Files',
        keybindings: [monaco.KeyMod.CtrlCmd | monaco.KeyMod.Shift | monaco.KeyCode.KeyS],
        contextMenuGroupId: '9_file',
        contextMenuOrder: 2,
        run: () => saveAllTabs()
    });
}

function beginNewFile(root = 'scripts', folderPath = '') {
    if (activeFileInput && activeFileInput.isConnected) {
        activeFileInput.focus();
        return;
    }
    const header = document.querySelector(`.folder-header[data-folder="${root}"]`);
    const container = document.querySelector(root === 'workspace' ? '.workspace-files' : '.scripts-files');
    if (!header || !container) return;
    const wrapper = header.parentElement.querySelector('.files-container-wrapper');
    if (wrapper.classList.contains('collapsed')) toggleFolder(header);
    const empty = container.querySelector('.files-empty');
    if (empty) empty.remove();
    const row = document.createElement('div');
    row.className = 'file-wrapper';
    const file = document.createElement('div');
    file.className = 'file';
    const input = document.createElement('input');
    input.className = 'file-name-input';
    input.placeholder = root === 'workspace' ? 'Filename or folder/file.lua' : 'New script.lua';
    if (folderPath) input.value = folderPath + '/';
    input.setAttribute('aria-label', 'New filename; Enter to create, Escape to cancel');
    activeFileInput = input;
    file.appendChild(input);
    row.appendChild(file);
    container.prepend(row);
    let creating = false;
    const cancel = () => {
        if (creating) return;
        row.remove();
        if (activeFileInput === input) activeFileInput = null;
        refreshFileSource(root, true);
    };
    input.addEventListener('blur', cancel);
    input.addEventListener('keydown', async event => {
        if (event.isComposing) return;
        if (event.key === 'Escape') {
            event.preventDefault();
            event.stopPropagation();
            cancel();
            return;
        }
        if (event.key !== 'Enter' || creating) return;
        event.preventDefault();
        event.stopPropagation();
        let name = input.value.trim();
        if (!name) return;
        if (!/\.[^/\\]+$/.test(name)) name += '.lua';
        creating = true;
        input.disabled = true;
        try {
            const content = root === 'workspace'
                ? await pywebview.api.CreateWorkspaceFile(name)
                : await pywebview.api.CreateScriptFile(name);
            row.remove();
            activeFileInput = null;
            await editorReady;
            createTab(root === 'scripts' ? name.replace(/\.lua$/, '') : name, content, root);
            refreshFileSource(root, true);
            sharedEditor.focus();
        } catch (error) {
            console.error('Error creating file:', error);
            creating = false;
            input.disabled = false;
            input.setAttribute('aria-invalid', 'true');
            input.focus();
            notify('error', "Couldn't create that file. Check the name and make sure it doesn't already exist.");
        }
    });
    input.focus();
}

function closeFileContextMenu(restoreFocus = false) {
    if (!fileContextMenu) return;
    fileContextMenu.remove();
    fileContextMenu = null;
    const origin = fileContextOrigin;
    fileContextOrigin = null;
    if (restoreFocus && origin && origin.isConnected) origin.focus({ preventScroll: true });
}

const menuPaths = {
    Save: 'M4 3h12l5 5v13H4zM8 3v6h8V3M8 21v-8h9v8',
    'Save All': 'M8 3h10l3 3v11H8zM3 7v14h14M12 17v-6h5v6',
    Rename: 'M4 16 16 4l4 4L8 20H4zM14 6l4 4M13 20h8',
    Duplicate: 'M8 8h13v13H8zM4 16H3V3h13v1',
    Delete: 'M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7M14 10v7',
    'Close Tab': 'M6 6l12 12M6 18 18 6',
    'Close Other Tabs': 'M3 5h18v14H3zM9 5v14M13 10l4 4m0-4-4 4',
    'New Tab': 'M3 4h18v16H3zM8 12h8M12 8v8',
    Open: 'M3 4h7l3 3h7v3M3 4v16h16l3-9H6l-3 9',
    success: 'M4 12l5 5L20 6',
    warning: 'M12 3 2 21h20zM12 10v4m0 3v.1',
    error: 'M6 6l12 12M6 18 18 6',
    info: 'M12 7v.1M10 11h2v6m-2 0h4'
};
function menuIcon(label) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    const path = document.createElementNS(svg.namespaceURI, 'path');
    for (const [key, value] of Object.entries({viewBox:'0 0 24 24', fill:'none', stroke:'currentColor',
        'stroke-width':1.8, 'stroke-linejoin':'round', 'stroke-linecap':'round', 'aria-hidden':true})) {
        svg.setAttribute(key, value);
    }
    path.setAttribute('d', menuPaths[label] || (label.startsWith('New') ?
        'M5 3h10l4 4v14H5zM9 13h6m-3-3v6' : menuPaths.Open));
    svg.appendChild(path);
    return svg;
}

function showFileContextMenu(event, items) {
    event.preventDefault();
    event.stopPropagation();
    closeFileContextMenu();
    fileContextOrigin = document.activeElement;
    const menu = document.createElement('div');
    menu.className = 'file-context-menu';
    menu.setAttribute('role', 'menu');
    menu.setAttribute('aria-label', 'File actions');
    for (const item of items) {
        const button = document.createElement(item.separator ? 'div' : 'button');
        if (item.separator) {
            button.className = 'context-separator';
            button.setAttribute('role', 'separator');
        } else {
            button.type = 'button';
            button.className = 'context-item' + (item.danger ? ' danger' : '');
            button.setAttribute('role', 'menuitem');
            button.disabled = item.disabled === true;
            const label = document.createElement('span');
            label.textContent = item.label;
            button.append(menuIcon(item.label), label);
            if (item.shortcut) {
                const shortcut = document.createElement('span');
                shortcut.className = 'context-shortcut';
                shortcut.textContent = item.shortcut;
                button.appendChild(shortcut);
            }
            button.addEventListener('click', () => {
                closeFileContextMenu(true);
                return Promise.resolve().then(item.run).catch(error => {
                    console.error('File action failed:', error);
                    notify('error', "Couldn't complete that action. Please try again.");
                });
            });
        }
        menu.appendChild(button);
    }
    fileContextMenu = menu;
    document.body.appendChild(menu);
    const x = event.clientX || 8;
    const y = event.clientY || 38;
    const bounds = menu.getBoundingClientRect();
    menu.style.left = `${Math.max(8, Math.min(x, window.innerWidth - bounds.width - 8))}px`;
    menu.style.top = `${Math.max(8, Math.min(y, window.innerHeight - bounds.height - 8))}px`;
    const buttons = Array.from(menu.querySelectorAll('button:not(:disabled)'));
    if (buttons[0]) buttons[0].focus({ preventScroll: true });
    menu.addEventListener('contextmenu', e => e.preventDefault());
    menu.addEventListener('keydown', e => {
        const index = buttons.indexOf(document.activeElement);
        let next = null;
        if (e.key === 'ArrowDown') next = (index + 1) % buttons.length;
        if (e.key === 'ArrowUp') next = (index - 1 + buttons.length) % buttons.length;
        if (e.key === 'Home') next = 0;
        if (e.key === 'End') next = buttons.length - 1;
        if (e.key === 'Escape') closeFileContextMenu(true);
        if (next !== null && buttons[next]) buttons[next].focus();
        if (next !== null || e.key === 'Escape') {
            e.preventDefault();
            e.stopPropagation();
        }
        if (e.key === 'Tab') closeFileContextMenu(true);
    });
}

function handleFileShortcut(event) {
    if (activeNavigationView !== 0 || !(event.ctrlKey || event.metaKey) || event.altKey) return false;
    const key = event.key.toLowerCase();
    const cycling = key === 'tab' || key === 'pagedown' || key === 'pageup';
    if (!cycling && key !== 's' && key !== 'n' && key !== 'w') return false;
    if ((key === 'w' || key === 'pagedown') && event.shiftKey) return false;
    if (key === 'pageup' && !event.shiftKey) return false;
    event.preventDefault();
    event.stopPropagation();
    if (activeFileConfirmation || (activeFileInput && event.target === activeFileInput) || (activeTabInput && event.target === activeTabInput)) return true;
    if (event.repeat && !cycling) return true;
    closeFileContextMenu();
    if (cycling) {
        cycleTabs((key === 'pageup' || (key === 'tab' && event.shiftKey)) ? -1 : 1);
    } else if (key === 's') {
        if (event.shiftKey) saveAllTabs();
        else saveTab();
    } else if (key === 'w') {
        requestCloseTab(activeEditorId);
    } else {
        createTab();
    }
    return true;
}

document.addEventListener('keydown', handleFileShortcut, true);
document.addEventListener('pointerdown', event => {
    if (fileContextMenu && !fileContextMenu.contains(event.target)) closeFileContextMenu();
}, true);
window.addEventListener('blur', () => closeFileContextMenu());
window.addEventListener('resize', () => closeFileContextMenu());
document.addEventListener('scroll', event => {
    if (fileContextMenu && !fileContextMenu.contains(event.target)) closeFileContextMenu();
}, true);

tabsContainer.addEventListener('contextmenu', event => {
    if (event.target.closest('.tab-name-input')) return;
    const tab = event.target.closest('.tab');
    const id = tab ? tab.getAttribute('data-editor-id') : activeEditorId;
    const items = [
        { label: 'New Tab', shortcut: 'Ctrl+N', run: () => createTab() },
        { separator: true },
        { label: 'Save', shortcut: 'Ctrl+S', disabled: !editors[id], run: () => saveTab(id) },
        { label: 'Save All', shortcut: 'Ctrl+Shift+S', disabled: !Object.keys(editors).length, run: () => saveAllTabs() }
    ];
    if (tab) {
        items.push(
            { separator: true },
            { label: 'Rename', disabled: !editorFiles[id], run: () => beginRenameTab(id, tab) },
            { separator: true },
            { label: 'Close Tab', shortcut: 'Ctrl+W', run: () => requestCloseTab(id, tab) },
            { label: 'Close Other Tabs', disabled: Object.keys(editors).length < 2, run: () => closeOtherTabs(id) }
        );
    }
    showFileContextMenu(event, items);
});

tabsContainer.addEventListener('mousedown', event => {
    if (event.button === 1 && event.target.closest('.tab')) event.preventDefault();
});

tabsContainer.addEventListener('auxclick', event => {
    if (event.button !== 1) return;
    const tab = event.target.closest('.tab');
    if (!tab) return;
    event.preventDefault();
    const id = tab.getAttribute('data-editor-id');
    requestCloseTab(id, tab);
});

tabsContainer.addEventListener('wheel', event => {
    if (event.ctrlKey || tabsContainer.scrollWidth <= tabsContainer.clientWidth) return;
    const delta = Math.abs(event.deltaX) > Math.abs(event.deltaY) ? event.deltaX : event.deltaY;
    if (!delta) return;
    event.preventDefault();
    tabsContainer.scrollLeft += delta;
}, { passive: false });

function explorerRootAt(event) {
    const section = event.target.closest('.folder-section');
    if (section) return section.querySelector('.folder-header').dataset.folder;
    let root = 'scripts';
    folderHeaders.forEach(header => {
        const bounds = header.getBoundingClientRect();
        if (bounds.height > 0 && event.clientY >= bounds.top) root = header.dataset.folder;
    });
    return root;
}

leftContainer.addEventListener('contextmenu', event => {
    const root = explorerRootAt(event);
    const container = event.target.closest('.files-container');
    const row = event.target.closest('.file');
    const folderRow = event.target.closest('.folder-row');
    const folderPath = folderRow && folderRow.getAttribute('data-folder-path');
    const data = container && fileContainers.get(container);
    const file = data && row && data.get(row);
    const name = file && tabFileName(root, file.name);
    const id = file && editorKeys[root + ':' + name];
    const items = [];
    if (file) {
        items.push(
            { label: 'Open', disabled: !!file.binary, run: () => openStoredFile(file, root) },
            { label: 'Save', shortcut: 'Ctrl+S', disabled: !editors[id], run: () => saveTab(id) },
            { separator: true },
            { label: 'Rename', run: () => beginRenameFile(file, root) },
            { label: 'Duplicate', run: () => duplicateStoredFile(file, root) },
            { label: 'Reveal in Explorer', run: () => revealStoredFile(file.name, root) },
            { separator: true },
            { label: 'Delete', danger: true, run: () => deleteStoredFile(file, root) },
            { separator: true }
        );
    } else if (folderPath) {
        items.push(
            { label: root === 'workspace' ? 'New File' : 'New Script', run: () => beginNewFile(root, folderPath) },
            { label: 'Reveal in Explorer', run: () => revealStoredFile(folderPath, root) },
            { separator: true }
        );
    }
    if (!folderPath) {
        items.push({ label: root === 'workspace' ? 'New File' : 'New Script', run: () => beginNewFile(root) });
    }
    if (root !== 'workspace') {
        items.push({ label: 'New Tab', shortcut: 'Ctrl+N', run: () => createTab() });
    }
    items.push({ label: 'Open Folder in Explorer', run: () => revealStoredFile('', root) });
    items.push(
        { separator: true },
        { label: 'Save All', shortcut: 'Ctrl+Shift+S', disabled: !Object.keys(editors).length, run: () => saveAllTabs() }
    );
    showFileContextMenu(event, items);
});

const fileContainers = new WeakMap();
const expandedExplorerFolders = new WeakMap();

function explorerExpandedSet(container) {
    let expanded = expandedExplorerFolders.get(container);
    if (!expanded) {
        expanded = new Set();
        expandedExplorerFolders.set(container, expanded);
    }
    return expanded;
}

function toggleExplorerFolder(row, container) {
    const item = row.closest('.folder-item');
    const path = row.getAttribute('data-folder-path');
    if (!item || !path) return;
    const expanded = !item.classList.toggle('collapsed');
    row.setAttribute('aria-expanded', String(expanded));
    const set = explorerExpandedSet(container);
    if (expanded) set.add(path);
    else set.delete(path);
}

function openStoredFile(file, source) {
    if (source === 'workspace' && file.binary) {
        notify('info', "This file can't be opened in the editor.");
        return;
    }
    const name = source === 'scripts' ? file.name.replace(/\.lua$/, '') : file.name;
    createTab(name, file.content, source);
}

function bindFileContainer(container, source) {
    let fileData = fileContainers.get(container);
    if (fileData) return fileData;
    fileData = new WeakMap();
    fileContainers.set(container, fileData);
    container.addEventListener('click', function(event) {
        const target = event.target;
        const folderRow = target && target.closest ? target.closest('.folder-row') : null;
        if (folderRow && container.contains(folderRow)) {
            toggleExplorerFolder(folderRow, container);
            return;
        }
        const fileDiv = target && target.closest ? target.closest('.file') : null;
        if (!fileDiv || !container.contains(fileDiv)) return;
        const fileObj = fileData.get(fileDiv);
        if (!fileObj) return;
        openStoredFile(fileObj, source);
    });
    container.addEventListener('keydown', function(event) {
        if (event.key !== 'Enter' && event.key !== ' ') return;
        const folderRow = event.target && event.target.closest ? event.target.closest('.folder-row') : null;
        if (!folderRow || !container.contains(folderRow)) return;
        event.preventDefault();
        toggleExplorerFolder(folderRow, container);
    });
    return fileData;
}

function compareExplorerNames(a, b) {
    return a.localeCompare(b, undefined, { numeric: true, sensitivity: 'base' });
}

function buildExplorerTree(filesArray) {
    const root = { folders: new Map(), files: [] };
    const ensureFolder = path => {
        let node = root;
        let built = '';
        for (const part of path.split('/').filter(Boolean)) {
            built = built ? built + '/' + part : part;
            let child = node.folders.get(part);
            if (!child) {
                child = { name: part, path: built, folders: new Map(), files: [] };
                node.folders.set(part, child);
            }
            node = child;
        }
        return node;
    };
    filesArray.forEach(entry => {
        if (!entry || typeof entry.name !== 'string') return;
        const normalized = entry.name.replace(/\\/g, '/').replace(/^\/+|\/+$/g, '');
        if (!normalized) return;
        if (entry.type === 'folder') {
            ensureFolder(normalized);
            return;
        }
        const slash = normalized.lastIndexOf('/');
        const parentPath = slash >= 0 ? normalized.slice(0, slash) : '';
        const displayName = slash >= 0 ? normalized.slice(slash + 1) : normalized;
        ensureFolder(parentPath).files.push({ entry: entry, displayName: displayName, path: normalized });
    });
    return root;
}

const explorerFolderIcon = '<svg class="folder-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>' +
    '<svg class="folder-glyph" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>';

function renderExplorerBranch(node, depth, parent, fileData, expandedSet) {
    const folders = Array.from(node.folders.values()).sort((a, b) => compareExplorerNames(a.name, b.name));
    const files = node.files.slice().sort((a, b) => compareExplorerNames(a.displayName, b.displayName));
    for (const folder of folders) {
        const folderItem = document.createElement('div');
        folderItem.className = 'folder-item';
        const isExpanded = expandedSet.has(folder.path);
        if (!isExpanded) folderItem.classList.add('collapsed');

        const row = document.createElement('div');
        row.className = 'folder-row';
        row.setAttribute('role', 'button');
        row.setAttribute('tabindex', '0');
        row.setAttribute('aria-expanded', String(isExpanded));
        row.setAttribute('data-folder-path', folder.path);
        row.title = folder.path;
        row.style.setProperty('--indent', (depth * 12) + 'px');
        row.innerHTML = explorerFolderIcon;

        const label = document.createElement('span');
        label.className = 'folder-name';
        label.textContent = folder.name;
        row.appendChild(label);

        const children = document.createElement('div');
        children.className = 'folder-children';
        renderExplorerBranch(folder, depth + 1, children, fileData, expandedSet);

        folderItem.appendChild(row);
        folderItem.appendChild(children);
        parent.appendChild(folderItem);
    }
    for (const item of files) {
        const fileObj = item.entry;
        const fileWrapper = document.createElement('div');
        fileWrapper.className = 'file-wrapper';

        const fileDiv = document.createElement('div');
        fileDiv.className = 'file';
        fileDiv.title = fileObj.name;
        fileDiv.style.setProperty('--indent', (depth * 12) + 'px');
        fileData.set(fileDiv, fileObj);

        const icon = document.createElement('span');
        icon.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/></svg>';
        fileDiv.appendChild(icon);

        const textNode = document.createElement('span');
        textNode.className = 'file-name';
        textNode.textContent = item.displayName;
        fileDiv.appendChild(textNode);

        fileWrapper.appendChild(fileDiv);
        parent.appendChild(fileWrapper);
    }
}

function renderFiles(filesArray, container, source) {
    if (!container || container.querySelector('.file-name-input')) return false;
    const fileData = bindFileContainer(container, source);
    container.innerHTML = '';
    if (filesArray.length === 0) {
        const empty = document.createElement('div');
        empty.className = 'files-empty';
        empty.textContent = source === 'workspace' ? 'No workspace files' : 'No scripts yet';
        container.appendChild(empty);
        return true;
    }
    const fragment = document.createDocumentFragment();
    const tree = buildExplorerTree(filesArray);
    renderExplorerBranch(tree, 0, fragment, fileData, explorerExpandedSet(container));
    container.appendChild(fragment);
    return true;
}

let scriptsSignature = '';

function fetchScripts() {
    if (document.querySelector('.scripts-files .file-name-input')) return Promise.resolve();
    if (scriptsFetching) {
        scriptsRefreshQueued = true;
        return Promise.resolve();
    }
    scriptsFetching = true;
    return pywebview.api.FetchStoredScripts().then(files => {
        if (files === scriptsSignature) return;
        if (renderFiles(JSON.parse(files), document.querySelector('.scripts-files'), 'scripts') !== false) {
            scriptsSignature = files;
        }
    }).catch(error => {
        console.error('Error fetching scripts:', error);
    }).finally(() => {
        scriptsFetching = false;
        if (scriptsRefreshQueued) {
            scriptsRefreshQueued = false;
            fetchScripts();
        }
    });
}

let workspaceSignature = null;

function fetchWorkspace() {
    if (document.querySelector('.workspace-files .file-name-input')) return Promise.resolve();
    if (workspaceFetching) {
        workspaceRefreshQueued = true;
        return Promise.resolve();
    }
    workspaceFetching = true;
    return pywebview.api.FetchWorkspaceFiles(workspaceSignature).then(response => {
        const result = JSON.parse(response);
        if (result.files === null) return;
        if (renderFiles(result.files, document.querySelector('.workspace-files'), 'workspace') !== false) {
            workspaceSignature = result.signature;
        }
    }).catch(error => {
        console.error('Error fetching workspace files:', error);
    }).finally(() => {
        workspaceFetching = false;
        if (workspaceRefreshQueued) {
            workspaceRefreshQueued = false;
            fetchWorkspace();
        }
    });
}

function setActiveNavigation(activeDiv) {
    topIsland.forEach(div => {
        div.classList.toggle('active', div === activeDiv);
        div.setAttribute('aria-pressed', String(div === activeDiv));
    });
}

function setNavigationView(index) {
    const views = [mainBackground, hubBackground, settingsBackground];
    if (index < 0 || index >= views.length || index === activeNavigationView) return;
    activeNavigationView = index;
    setActiveNavigation(topIsland[index]);
    customDropdownInstances.forEach(instance => instance.close(false));
    views.forEach((view, i) => {
        const active = i === index;
        view.classList.toggle('view-inactive', !active);
        view.inert = !active;
        view.setAttribute('aria-hidden', String(!active));
    });
    if (index === 0) {
        layoutActiveEditor();
        flushFileChanges();
    } else if (index === 1) {
        onHubViewShown();
    }
}

const firstIcon = topIsland[0];
setActiveNavigation(firstIcon);

topIsland.forEach((div, index) => {
    div.addEventListener('click', () => setNavigationView(index));
});

const customDropdownInstances = new Set();

function createCustomDropdown(root, config) {
    const options = config.options || [];
    let currentValue = config.value;
    let isOpen = false;
    let highlightIndex = Math.max(0, options.findIndex(o => o.value === currentValue));

    root.classList.add('ui-dropdown');

    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = 'ui-dropdown-trigger';
    trigger.setAttribute('aria-haspopup', 'listbox');
    trigger.setAttribute('aria-expanded', 'false');
    if (config.ariaLabel) trigger.setAttribute('aria-label', config.ariaLabel);

    const label = document.createElement('span');
    label.className = 'ui-dropdown-label';
    const chevron = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    chevron.setAttribute('class', 'ui-dropdown-chevron');
    chevron.setAttribute('viewBox', '0 0 24 24');
    chevron.setAttribute('fill', 'none');
    chevron.setAttribute('stroke', 'currentColor');
    chevron.setAttribute('stroke-width', '2');
    chevron.setAttribute('stroke-linecap', 'round');
    chevron.setAttribute('stroke-linejoin', 'round');
    chevron.setAttribute('aria-hidden', 'true');
    const chevronPath = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    chevronPath.setAttribute('d', 'm9 18 6-6-6-6');
    chevron.appendChild(chevronPath);

    trigger.appendChild(label);
    trigger.appendChild(chevron);

    const menu = document.createElement('div');
    menu.className = 'ui-dropdown-menu';
    menu.setAttribute('role', 'listbox');
    if (config.ariaLabel) menu.setAttribute('aria-label', config.ariaLabel);

    const optionButtons = options.map((option, index) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'ui-dropdown-option';
        btn.id = `${root.id || 'dropdown'}-option-${index}`;
        btn.setAttribute('role', 'option');
        btn.textContent = option.label;
        btn.tabIndex = -1;
        btn.addEventListener('click', event => {
            event.stopPropagation();
            chooseOption(index);
        });
        btn.addEventListener('mouseenter', () => {
            if (isOpen) setHighlight(index);
        });
        menu.appendChild(btn);
        return btn;
    });

    root.appendChild(trigger);
    root.appendChild(menu);

    function renderSelection() {
        const selected = options.find(o => o.value === currentValue) || options[0];
        label.textContent = selected ? selected.label : '';
        optionButtons.forEach((btn, index) => {
            const active = options[index].value === currentValue;
            btn.classList.toggle('selected', active);
            btn.setAttribute('aria-selected', String(active));
        });
    }

    function setHighlight(index) {
        if (!options.length) return;
        highlightIndex = ((index % options.length) + options.length) % options.length;
        optionButtons.forEach((btn, i) => btn.classList.toggle('highlighted', i === highlightIndex));
        trigger.setAttribute('aria-activedescendant', optionButtons[highlightIndex].id);
    }

    function onDocPointerDown(event) {
        if (!root.contains(event.target)) closeMenu(false);
    }

    function openMenu(index) {
        if (isOpen) return;
        customDropdownInstances.forEach(instance => {
            if (instance !== api) instance.close(false);
        });
        isOpen = true;
        root.classList.add('open');
        trigger.setAttribute('aria-expanded', 'true');
        const selectedIndex = typeof index === 'number' ? index : options.findIndex(o => o.value === currentValue);
        setHighlight(selectedIndex >= 0 ? selectedIndex : 0);
        document.addEventListener('pointerdown', onDocPointerDown, true);
    }

    function closeMenu(returnFocus = false) {
        if (!isOpen) return;
        isOpen = false;
        root.classList.remove('open');
        trigger.setAttribute('aria-expanded', 'false');
        trigger.removeAttribute('aria-activedescendant');
        optionButtons.forEach(btn => btn.classList.remove('highlighted'));
        document.removeEventListener('pointerdown', onDocPointerDown, true);
        if (returnFocus) trigger.focus({ preventScroll: true });
    }

    function chooseOption(index) {
        const option = options[index];
        if (!option) return;
        const changed = option.value !== currentValue;
        currentValue = option.value;
        renderSelection();
        closeMenu(true);
        if (changed && typeof config.onChange === 'function') config.onChange(currentValue);
    }

    trigger.addEventListener('click', () => {
        if (isOpen) closeMenu(false);
        else openMenu();
    });

    trigger.addEventListener('keydown', event => {
        if (!isOpen) {
            if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Enter' || event.key === ' ') {
                event.preventDefault();
                event.stopPropagation();
                openMenu();
            }
            return;
        }
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Home' || event.key === 'End' ||
            event.key === 'Enter' || event.key === ' ' || event.key === 'Escape' || event.key === 'Tab') {
            event.stopPropagation();
        }
        switch (event.key) {
            case 'ArrowDown':
                event.preventDefault();
                setHighlight(highlightIndex + 1);
                break;
            case 'ArrowUp':
                event.preventDefault();
                setHighlight(highlightIndex - 1);
                break;
            case 'Home':
                event.preventDefault();
                setHighlight(0);
                break;
            case 'End':
                event.preventDefault();
                setHighlight(options.length - 1);
                break;
            case 'Enter':
            case ' ':
                event.preventDefault();
                chooseOption(highlightIndex);
                break;
            case 'Escape':
                event.preventDefault();
                closeMenu(true);
                break;
            case 'Tab':
                closeMenu(false);
                break;
        }
    });

    renderSelection();
    const api = {
        open: openMenu,
        close: closeMenu,
        get value() { return currentValue; },
        set(value) {
            if (options.some(o => o.value === value)) {
                currentValue = value;
                renderSelection();
            }
        }
    };
    customDropdownInstances.add(api);
    return api;
}

const hubGrid = document.getElementById('hubGrid');
const hubSearchInput = document.getElementById('hubSearch');
const hubPagination = document.getElementById('hubPagination');
const hubPageNumbers = document.getElementById('hubPageNumbers');
const hubPrevPage = document.getElementById('hubPrevPage');
const hubNextPage = document.getElementById('hubNextPage');

const hubState = {
    provider: 'scriptblox',
    query: '',
    sort: 'recent',
    page: 1,
    totalPages: 1,
    items: [],
    hasMore: false,
    loading: false,
    loadedOnce: false,
    error: '',
    requestId: 0,
    pageCache: new Map(),
    viewCache: new Map()
};

const hubProviderDropdown = createCustomDropdown(document.getElementById('hubProviderDropdown'), {
    ariaLabel: 'Provider',
    value: hubState.provider,
    options: [
        { value: 'scriptblox', label: 'Script Blox' },
        { value: 'robloxscripts', label: 'Roblox Scripts' }
    ],
    onChange: nextProvider => selectHubProvider(nextProvider)
});
const hubSortDropdown = createCustomDropdown(document.getElementById('hubSortDropdown'), {
    ariaLabel: 'Sort scripts',
    value: hubState.sort,
    options: [
        { value: 'recent', label: 'Recent' },
        { value: 'popular', label: 'Popular' }
    ],
    onChange: nextSort => {
        if (hubSearchTimer) {
            clearTimeout(hubSearchTimer);
            hubSearchTimer = null;
        }
        hubState.sort = nextSort;
        hubState.query = hubSearchInput.value.trim().slice(0, 80);
        loadHubScripts(1);
    }
});

function hubCacheGet(map, key) {
    const entry = map.get(key);
    if (!entry) return null;
    if (Date.now() - entry.time > 45000) {
        map.delete(key);
        return null;
    }
    return entry.data;
}

function hubCacheSet(map, key, data) {
    if (map.size >= 40) map.delete(map.keys().next().value);
    map.set(key, { time: Date.now(), data });
}

function hubViewKey() {
    return `${hubState.provider}|${hubState.query.toLowerCase()}|${hubState.sort}`;
}

function saveHubView() {
    if (!hubState.items.length) return;
    hubCacheSet(hubState.viewCache, hubViewKey(), {
        items: hubState.items,
        page: hubState.page,
        totalPages: hubState.totalPages,
        hasMore: hubState.hasMore
    });
}

function hubPageTokens() {
    const page = hubState.page;
    const last = Math.max(1, hubState.totalPages);
    const set = new Set([1, last]);
    for (let i = page - 2; i <= page + 2; i++) {
        if (i >= 1 && i <= last) set.add(i);
    }
    const nums = [...set].sort((a, b) => a - b);
    const tokens = [];
    for (let i = 0; i < nums.length; i++) {
        if (i > 0 && nums[i] - nums[i - 1] > 1) tokens.push('ellipsis');
        tokens.push(nums[i]);
    }
    return tokens;
}

function updateHubChrome() {
    const hasNext = hubState.hasMore || hubState.page < hubState.totalPages;
    hubPagination.hidden = hubState.items.length === 0 && !hubState.loading;
    hubPrevPage.disabled = hubState.loading || hubState.page <= 1;
    hubNextPage.disabled = hubState.loading || !hasNext;
    hubPageNumbers.textContent = '';
    for (const token of hubPageTokens()) {
        if (token === 'ellipsis') {
            const span = document.createElement('span');
            span.className = 'hub-page-ellipsis';
            span.textContent = '\u2026';
            hubPageNumbers.appendChild(span);
        } else {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'hub-page-btn hub-page-num' + (token === hubState.page ? ' active' : '');
            btn.textContent = String(token);
            if (token === hubState.page) btn.setAttribute('aria-current', 'page');
            btn.disabled = hubState.loading;
            btn.addEventListener('click', () => {
                if (!hubState.loading && token !== hubState.page) loadHubScripts(token);
            });
            hubPageNumbers.appendChild(btn);
        }
    }
}

function showHubMessage(text, withRetry) {
    hubGrid.textContent = '';
    const box = document.createElement('div');
    box.className = 'hub-status-box';
    const label = document.createElement('span');
    label.textContent = text;
    box.appendChild(label);
    if (withRetry) {
        const retry = document.createElement('button');
        retry.type = 'button';
        retry.className = 'hub-action-btn';
        retry.textContent = 'Try again';
        retry.addEventListener('click', () => loadHubScripts(hubState.page || 1, true));
        box.appendChild(retry);
    }
    hubGrid.appendChild(box);
}

function buildHubCard(item) {
    const card = document.createElement('div');
    card.className = 'hub-card';

    const media = document.createElement('div');
    media.className = 'hub-card-media';
    const fallback = document.createElement('div');
    fallback.className = 'hub-card-fallback';
    fallback.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg>';
    media.appendChild(fallback);
    if (typeof item.image === 'string' && /^https?:\/\//i.test(item.image)) {
        const img = document.createElement('img');
        img.loading = 'lazy';
        img.decoding = 'async';
        img.referrerPolicy = 'no-referrer';
        img.alt = '';
        img.addEventListener('error', () => img.remove());
        img.src = item.image;
        media.appendChild(img);
    }
    card.appendChild(media);

    const body = document.createElement('div');
    body.className = 'hub-card-body';
    const title = document.createElement('div');
    title.className = 'hub-card-title';
    title.textContent = item.title;
    body.appendChild(title);

    const tags = document.createElement('div');
    tags.className = 'hub-card-tags';
    const addTag = (text, extraClass) => {
        if (!text) return;
        const tag = document.createElement('span');
        tag.className = 'hub-tag' + (extraClass ? ' ' + extraClass : '');
        tag.textContent = text;
        tag.title = text;
        tags.appendChild(tag);
    };
    addTag(item.gameName);
    addTag(item.badge, (item.badge === 'Key' || item.badge === 'Paid') ? 'key' : '');
    addTag(item.viewsText);
    if (tags.children.length) body.appendChild(tags);

    const desc = document.createElement('div');
    desc.className = 'hub-card-desc';
    desc.textContent = item.description || item.gameName || 'Community script';
    body.appendChild(desc);

    const actions = document.createElement('div');
    actions.className = 'hub-card-actions';
    const openBtn = document.createElement('button');
    openBtn.type = 'button';
    openBtn.className = 'hub-card-btn';
    openBtn.textContent = 'Open';
    const execBtn = document.createElement('button');
    execBtn.type = 'button';
    execBtn.className = 'hub-card-btn primary';
    execBtn.textContent = 'Execute';
    openBtn.addEventListener('click', () => handleHubOpen(item, openBtn, execBtn));
    execBtn.addEventListener('click', () => handleHubExecute(item, openBtn, execBtn));
    actions.appendChild(openBtn);
    actions.appendChild(execBtn);
    body.appendChild(actions);

    card.appendChild(body);
    return card;
}

function renderHubList() {
    hubGrid.classList.toggle('loading', hubState.loading && hubState.items.length > 0);
    if (!hubState.items.length) {
        if (hubState.loading) showHubMessage('Loading scripts...', false);
        else if (hubState.error) showHubMessage(hubState.error, true);
        else showHubMessage('No scripts found. Try a different search or provider.', false);
        return;
    }
    if (hubState.loading) return;
    hubGrid.textContent = '';
    const fragment = document.createDocumentFragment();
    for (const item of hubState.items) fragment.appendChild(buildHubCard(item));
    hubGrid.appendChild(fragment);
}

async function loadHubScripts(page = 1, force = false) {
    if (typeof pywebview === 'undefined' || !pywebview.api) return;
    page = Math.max(1, Math.floor(Number(page) || 1));
    const viewKey = hubViewKey();
    const cached = !force ? hubCacheGet(hubState.pageCache, `${viewKey}|${page}`) : null;
    const reqId = ++hubState.requestId;
    if (cached) {
        hubState.loading = false;
        hubState.error = '';
        hubState.page = cached.page || page;
        hubState.items = cached.items;
        hubState.hasMore = cached.hasMore;
        hubState.totalPages = cached.totalPages || hubState.page;
        hubState.loadedOnce = true;
        updateHubChrome();
        renderHubList();
        hubGrid.scrollTop = 0;
        saveHubView();
        return;
    }
    hubState.loading = true;
    hubState.error = '';
    if (!hubState.items.length) hubState.page = page;
    updateHubChrome();
    renderHubList();
    try {
        const raw = await pywebview.api.FetchHubScripts(hubState.provider, hubState.query, page, hubState.sort);
        const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
        if (reqId !== hubState.requestId) return;
        if (!result || !result.success) throw new Error((result && result.message) || "Couldn't load scripts.");
        const items = Array.isArray(result.items) ? result.items : [];
        const totalPages = Math.max(1, Number(result.totalPages) || (result.hasMore ? page + 1 : page));
        hubCacheSet(hubState.pageCache, `${viewKey}|${page}`, { items, hasMore: !!result.hasMore, totalPages, page: result.page || page });
        hubState.items = items;
        hubState.hasMore = !!result.hasMore;
        hubState.totalPages = totalPages;
        hubState.page = result.page || page;
        hubState.loadedOnce = true;
        hubGrid.scrollTop = 0;
    } catch (error) {
        if (reqId !== hubState.requestId) return;
        hubState.error = String((error && error.message) || "Couldn't load scripts. Check your connection and try again.");
        hubState.items = [];
    } finally {
        if (reqId === hubState.requestId) {
            hubState.loading = false;
            updateHubChrome();
            renderHubList();
            if (!hubState.error) saveHubView();
        }
    }
}

function onHubViewShown() {
    updateHubChrome();
    if (!hubState.loadedOnce && !hubState.loading) loadHubScripts(1);
}

function selectHubProvider(nextProvider) {
    if (!nextProvider || nextProvider === hubState.provider) return;
    if (hubSearchTimer) {
        clearTimeout(hubSearchTimer);
        hubSearchTimer = null;
    }
    saveHubView();
    hubState.provider = nextProvider;
    hubState.query = hubSearchInput.value.trim().slice(0, 80);
    hubState.page = 1;
    hubState.totalPages = 1;
    hubState.error = '';
    hubState.items = [];
    hubState.hasMore = false;
    const saved = hubCacheGet(hubState.viewCache, hubViewKey());
    if (saved) {
        hubState.requestId++;
        hubState.loading = false;
        hubState.items = saved.items;
        hubState.page = saved.page;
        hubState.totalPages = saved.totalPages || saved.page;
        hubState.hasMore = saved.hasMore;
        hubState.loadedOnce = true;
        updateHubChrome();
        renderHubList();
    } else {
        hubState.loadedOnce = false;
        loadHubScripts(1);
    }
}

let hubSearchTimer = null;

function submitHubSearch(force = false) {
    const nextQuery = hubSearchInput.value.trim().slice(0, 80);
    if (!force && nextQuery === hubState.query) return;
    hubState.query = nextQuery;
    loadHubScripts(1, force);
}

hubPrevPage.addEventListener('click', () => {
    if (!hubState.loading && hubState.page > 1) loadHubScripts(hubState.page - 1);
});
hubNextPage.addEventListener('click', () => {
    if (!hubState.loading && (hubState.hasMore || hubState.page < hubState.totalPages)) loadHubScripts(hubState.page + 1);
});
hubSearchInput.addEventListener('input', () => {
    if (hubSearchTimer) clearTimeout(hubSearchTimer);
    hubSearchTimer = setTimeout(() => {
        hubSearchTimer = null;
        submitHubSearch(false);
    }, 350);
});
hubSearchInput.addEventListener('keydown', event => {
    if (event.key === 'Enter' && !event.isComposing) {
        event.preventDefault();
        if (hubSearchTimer) {
            clearTimeout(hubSearchTimer);
            hubSearchTimer = null;
        }
        submitHubSearch(true);
    } else if (event.key === 'Escape') {
        if (hubSearchTimer) {
            clearTimeout(hubSearchTimer);
            hubSearchTimer = null;
        }
        hubSearchInput.value = '';
        submitHubSearch(true);
    }
});

function getHubScriptContent(item) {
    if (item._content) return Promise.resolve(item._content);
    if (!item._contentPromise) {
        item._contentPromise = pywebview.api.FetchHubScriptSource(item.provider, item.slug, item.loader || '')
            .then(raw => {
                const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
                if (!result || !result.success || !result.content) throw new Error((result && result.message) || "Couldn't load this script.");
                item._content = String(result.content);
                return item._content;
            })
            .catch(error => {
                item._contentPromise = null;
                throw error;
            });
    }
    return item._contentPromise;
}

function hubTabLabel(title) {
    const clean = String(title || '').replace(/[<>:"/\\|?*\x00-\x1f]/g, ' ').replace(/\s+/g, ' ').replace(/^[. ]+|[. ]+$/g, '').slice(0, 34).trim();
    return clean || 'Script';
}

async function handleHubOpen(item, openBtn, execBtn) {
    if (openBtn.disabled) return;
    openBtn.disabled = true;
    execBtn.disabled = true;
    openBtn.textContent = 'Opening...';
    try {
        const content = await getHubScriptContent(item);
        setNavigationView(0);
        await editorReady;
        let editorId = createTab(undefined, content, 'scripts', false);
        if (editorId && typeof editorId.then === 'function') editorId = await editorId;
        if (editorId && editorFiles[editorId] && tabElements[editorId]) {
            const tab = tabElements[editorId];
            const span = tab.querySelector('span');
            if (span) {
                const label = hubTabLabel(item.title);
                editorFiles[editorId].name = label;
                span.textContent = label;
                updateTabUnsaved(editorId);
            }
            switchTab(editorId);
        }
    } catch (error) {
        console.error('Error opening hub script:', error);
        notify('error', (error && error.message) || "Couldn't open this script.");
    } finally {
        openBtn.disabled = false;
        execBtn.disabled = false;
        openBtn.textContent = 'Open';
    }
}

async function handleHubExecute(item, openBtn, execBtn) {
    if (execBtn.disabled) return;
    openBtn.disabled = true;
    execBtn.disabled = true;
    execBtn.textContent = 'Running...';
    try {
        const content = await getHubScriptContent(item);
        const raw = await pywebview.api.ExecuteScript(content);
        const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
        refreshStatus();
        if (result && result.success) {
            notify('success', 'Script executed.');
            fetchWorkspace();
        } else if (!result || typeof result.success === 'undefined') {
            notify('error', "Couldn't run this script. Check that you're attached and try again.");
        }
    } catch (error) {
        refreshStatus();
        console.error('Error executing hub script:', error);
        notify('error', (error && error.message) || "Couldn't run this script. Check your connection and try again.");
    } finally {
        openBtn.disabled = false;
        execBtn.disabled = false;
        execBtn.textContent = 'Execute';
    }
}

updateHubChrome();

window.addEventListener('pywebviewready', function () {
    pywebview.api.FetchAppVersion().then((version) => {
        versionLabel.textContent = `v${version}`
    })

    pywebview.api.WatchFiles().catch(error => {
        console.error('Error starting file watcher:', error);
        notify('error', "Couldn't watch your files. Restart the app to try again.");
    }).finally(() => {
        fetchScripts();
        fetchWorkspace();
    });

    pywebview.api.FetchIDEData().then((data) => {
        try {
            loadAutocompleteData(JSON.parse(data));
        } catch (error) {
            console.error('Error parsing IDE data:', error);
        }
    }).catch((error) => {
        console.error('Error loading IDE data:', error);
    });


    setInterval(() => {
        if (document.hidden || !tabsDirty || tabsSaving) return;
        const tabsData = Object.keys(editors).map(editorId => {
            const editor = editors[editorId];
            const tab = tabElements[editorId];
            const fileInfo = editorFiles[editorId] || { name: tab ? (tab.querySelector('span') || { textContent: editorId }).textContent : editorId, root: 'scripts' };
            const tabName = fileInfo.name;
            return { name: tabName, content: editor.getValue(), root: fileInfo.root,
                fileName: fileInfo.associated ? fileInfo.name : null };
        });
        tabsSaving = true;
        const revision = tabsRevision;
        pywebview.api.SaveTabs(JSON.stringify(tabsData)).then(() => {
            if (tabsRevision === revision) tabsDirty = false;
        }).catch(error => {
            console.error('Error saving tabs:', error);
        }).finally(() => {
            tabsSaving = false;
        });
    }, 5000);

    Promise.all([pywebview.api.LoadTabs(), editorReady]).then(([tabsJson]) => {
        const response = JSON.parse(tabsJson);
        const tabs = response.tabs;

        if (response.count > 0) {
            tabs.forEach(tab => {
                const fileName = typeof tab.fileName === 'string' ? tab.fileName : undefined;
                createTab(fileName, tab.content, tab.root, tab.saved === true, true, fileName ? null : tab.name);
            });
            tabsDirty = false;
            tabsRevision = 0;
        } else {
            console.log('No saved tabs to load');
            createTab();
        }
    }).catch(error => {
        console.log('Error loading tabs:', error);
    }).finally(finishStartup);

});


document.addEventListener('DOMContentLoaded', function() {
    const clearButton = document.getElementById('clear');
    clearButton.addEventListener('click', function() {
        if (activeEditorId !== null && editors.hasOwnProperty(activeEditorId)) {
            const activeEditor = editors[activeEditorId];
            console.log(activeEditor)
            activeEditor.setValue('');
        }
    });

    if (attachButton) {
        attachButton.addEventListener('click', async function() {
            if (injectionState) {
                notify("info", "Already attached to Roblox.");
                return;
            }
            if (injecting) return;
            injecting = true;

            let running = false;
            let checkMessage = "Couldn't check for Roblox. Try again.";
            try {
                const check = JSON.parse(await pywebview.api.CheckRoblox());
                running = Boolean(check.running);
                if (!running) checkMessage = check.message || "Roblox is not running. Open Roblox and join a game first.";
            } catch (error) {}

            if (!running) {
                injecting = false;
                injectionState = false;
                setStatus('');
                notify("error", checkMessage);
                return;
            }

            setStatus('busy');
            try {
                const result = JSON.parse(await pywebview.api.InitInject());
                injecting = false;
                if (result.success) {
                    injectionState = true;
                    setStatus(result.waiting ? 'waiting' : 'on');
                } else {
                    injectionState = false;
                    setStatus('');
                }
                notify(result.success ? "success" : "error", result.message);
            } catch (error) {
                injecting = false;
                injectionState = false;
                setStatus('');
                notify("error", "Couldn't attach to Roblox. Restart Roblox and try again.");
            }
        });
    }

    if (executeButton) {
        executeButton.addEventListener('click', function() {
            const activeEditor = editors[activeEditorId];
            pywebview.api.ExecuteScript(activeEditor.getValue()).then(() => {
                refreshStatus();
                fetchWorkspace();
            }).catch(() => {
                refreshStatus();
                notify("error", "Couldn't run your script. Restart Roblox and try again.");
            });
        });
    }

});

if (minimize) {
    minimize.addEventListener('click', function() {
        pywebview.api.MinimizeWindow()
    });
}

function setWindowMaximized(maximized) {
    if (!maximizeButton) return;
    const active = Boolean(maximized);
    maximizeButton.dataset.maximized = String(active);
    const label = active ? 'Restore' : 'Maximize';
    maximizeButton.setAttribute('aria-label', label);
    maximizeButton.dataset.tooltip = label;
}

if (maximizeButton) {
    maximizeButton.addEventListener('click', function() {
        pywebview.api.ToggleMaximizeWindow()
    });
}

if (closeButton) {
    closeButton.addEventListener('click', function() {
        pywebview.api.CloseWindow()
    });
}

const folderAnimations = new WeakMap();

function toggleFolder(header) {
    const section = header.parentElement;
    const wrapper = section.querySelector('.files-container-wrapper');
    if (!wrapper) return;
    const sections = Array.from(section.parentElement.children);
    const positions = sections.map(item => item.getBoundingClientRect().top);
    sections.forEach(item => {
        const animation = folderAnimations.get(item);
        if (animation) animation.cancel();
    });
    const reveal = folderAnimations.get(wrapper);
    if (reveal) reveal.cancel();

    const collapsed = wrapper.classList.toggle('collapsed');
    wrapper.inert = collapsed;
    header.setAttribute('aria-expanded', String(!collapsed));
    const arrow = header.querySelector('.folder-arrow');
    if (arrow) arrow.classList.toggle('rotated', !collapsed);
    if (reduceMotion || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const offsets = sections.map((item, index) => positions[index] - item.getBoundingClientRect().top);
    sections.forEach((item, index) => {
        if (Math.abs(offsets[index]) < 0.5) return;
        folderAnimations.set(item, item.animate([
            { transform: `translateY(${offsets[index]}px)` },
            { transform: 'translateY(0)' }
        ], { duration: 180, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' }));
    });
    if (!collapsed) {
        folderAnimations.set(wrapper, wrapper.animate([
            { opacity: 0, transform: 'translateY(-4px)', clipPath: 'inset(0 0 100% 0)' },
            { opacity: 1, transform: 'translateY(0)', clipPath: 'inset(0)' }
        ], { duration: 180, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' }));
    }
}

folderHeaders.forEach(header => {
    const wrapper = header.parentElement.querySelector('.files-container-wrapper');
    const collapsed = Boolean(wrapper && wrapper.classList.contains('collapsed'));
    if (wrapper) wrapper.inert = collapsed;
    header.setAttribute('aria-expanded', String(!collapsed));
    const arrow = header.querySelector('.folder-arrow');
    if (arrow) arrow.classList.toggle('rotated', !collapsed);
    header.addEventListener('click', () => toggleFolder(header));
});

let activeNotification = null;
let notificationDismissTimer = null;
let notificationRemoveTimer = null;
const notificationKinds = {
    error: true,
    success: true,
    warning: true,
    info: true
};

function notify(type, message) {
    const requested = String(type || 'info').toLowerCase();
    const kind = requested === 'warn' ? 'warning' : (notificationKinds[requested] ? requested : 'info');
    const text = String(message ?? '').trim();
    if (!text) return;
    if (text.includes('detached!')) {
        injectionState = false;
    }

    if (notificationDismissTimer) {
        clearTimeout(notificationDismissTimer);
        notificationDismissTimer = null;
    }
    if (notificationRemoveTimer) {
        clearTimeout(notificationRemoveTimer);
        notificationRemoveTimer = null;
    }
    let notification = activeNotification;
    const entering = !notification || !notification.isConnected || notification.classList.contains('hide');
    if (!notification || !notification.isConnected) {
        notification = document.createElement('div');
        notification.className = 'notification';
        notification.setAttribute('role', 'status');
        notification.setAttribute('aria-live', 'polite');
        notification.setAttribute('aria-atomic', 'true');
        const messageElement = document.createElement('div');
        messageElement.className = 'notification-message';
        const symbol = document.createElement('span');
        symbol.className = 'notice-symbol';
        symbol.setAttribute('aria-hidden', 'true');
        notification.append(symbol, messageElement);
        document.body.appendChild(notification);
        activeNotification = notification;
    }
    const messageElement = notification.querySelector('.notification-message');
    if (messageElement.textContent !== text) messageElement.textContent = text;
    Object.keys(notificationKinds).forEach(value => notification.classList.remove(value));
    notification.classList.add(kind);
    notification.querySelector('.notice-symbol').replaceChildren(menuIcon(kind));
    notification.setAttribute('aria-label', kind);
    if (entering) {
        notification.classList.remove('hide');
        notification.classList.add('show');
    }
    const hold = Math.min(7000, Math.max({ success: 2200, info: 3400, warning: 4200, error: 4800 }[kind], text.length * 40));
    notificationDismissTimer = setTimeout(() => {
        notificationDismissTimer = null;
        if (activeNotification !== notification) return;
        notification.classList.remove('show');
        notification.classList.add('hide');
        notificationRemoveTimer = setTimeout(() => {
            notificationRemoveTimer = null;
            if (activeNotification !== notification) return;
            notification.remove();
            activeNotification = null;
        }, 140);
    }, hold);
}

function setAnimDuration(speed) {
    reduceMotion = speed !== 'restore';
    settingsBackground.classList.toggle('reduce-motion', reduceMotion);
    const skipUrls = [
        'https://fonts.googleapis.com/css',
        '/monaco/'
    ];

    for (let i = 0; i < document.styleSheets.length; i++) {
        const sheet = document.styleSheets[i];

        if (sheet.href && skipUrls.some(url => sheet.href.startsWith(url) || sheet.href.includes(url))) {
            console.log("Skipping:", sheet.href);
            continue;
        }

        try {
            const rules = sheet.cssRules || sheet.rules;
            for (let j = 0; j < rules.length; j++) {
                const rule = rules[j];
                if (rule.type === CSSRule.STYLE_RULE) {
                    const ruleSelector = rule.selectorText;

                    if (rule.style.animationName !== '') {
                        if (!orgDuration[ruleSelector]) {
                            orgDuration[ruleSelector] = {
                                animation: rule.style.animationDuration,
                                transition: rule.style.transitionDuration
                            };
                        }
                        rule.style.animationDuration = speed === "restore" ? orgDuration[ruleSelector].animation : speed;
                    }

                    if (rule.style.transitionDuration !== '') {
                        if (!orgDuration[ruleSelector]) {
                            orgDuration[ruleSelector] = {
                                animation: rule.style.animationDuration,
                                transition: rule.style.transitionDuration
                            };
                        }
                        rule.style.transitionDuration = speed === "restore" ? orgDuration[ruleSelector].transition : speed;
                    }
                }
            }
        } catch (e) {
            console.error(sheet.href);
            continue;
        }
    }
}

function applyEditorSetting(key, enabled) {
    if (key === 'luaSuggestions') editorSuggestionsEnabled = enabled;
    if (!sharedEditor) return;
    switch (key) {
        case 'luaSuggestions':
            sharedEditor.updateOptions({
                quickSuggestions: enabled,
                suggestOnTriggerCharacters: enabled,
                wordBasedSuggestions: enabled,
                acceptSuggestionOnEnter: enabled ? 'on' : 'off',
                tabCompletion: enabled ? 'on' : 'off'
            });
            break;
        case 'minimap':
            sharedEditor.updateOptions({ minimap: { enabled, showSlider: 'always' } });
            break;
        case 'smoothCursor':
            sharedEditor.updateOptions({ cursorSmoothCaretAnimation: enabled });
            break;
        case 'smoothScroll':
            sharedEditor.updateOptions({ smoothScrolling: enabled });
            break;
    }
}

settingsType2Buttons.forEach(button => {
    button.type = 'button';
    const settingKey = button.getAttribute('data-setting');
    setToggleVisual(button, settingKey ? editorSettingDefaults[settingKey] : false);
    button.addEventListener('click', function() {
        const nextState = button.getAttribute('data-enabled') !== 'true';
        setToggleVisual(button, nextState);
        if (settingKey) {
            applyEditorSetting(settingKey, nextState);
            return;
        }
        switch (button.getAttribute('data-action')) {
            case 'topMost':
                pywebview.api.topMost(nextState ? 'enable' : 'disable');
                break;
            case 'lockSize':
                toggleWindowResize(nextState);
                break;
            case 'reduceAnimations':
                setAnimDuration(nextState ? '0.001s' : 'restore');
                break;
            case 'console':
                window.setConsoleVisible(nextState, true);
                break;
        }
    });
});

let appliedFontSize = editorSettingDefaults.fontSize;

function syncFontSizeSlider(snap = false) {
    if (!fontSizeSlider) return;
    const raw = Math.min(28, Math.max(10, Number(fontSizeSlider.value) || editorSettingDefaults.fontSize));
    const size = Math.round(raw);
    if (snap) fontSizeSlider.value = String(size);
    setRangeProgress(fontSizeSlider);
    fontSizeSlider.setAttribute('aria-valuetext', `${size} pixels`);
    const valueLabel = fontSizeSlider.parentElement.querySelector('.slider-value');
    if (valueLabel) valueLabel.textContent = `${size}px`;
    if (appliedFontSize !== size) {
        appliedFontSize = size;
        if (sharedEditor) sharedEditor.updateOptions({ fontSize: size });
    }
}

if (fontSizeSlider) {
    fontSizeSlider.addEventListener('input', () => syncFontSizeSlider());
    fontSizeSlider.addEventListener('change', () => syncFontSizeSlider(true));
    fontSizeSlider.addEventListener('keydown', event => {
        const keys = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End'];
        if (!keys.includes(event.key)) return;
        event.preventDefault();
        const current = Math.round(Number(fontSizeSlider.value) || editorSettingDefaults.fontSize);
        let next = current;
        if (event.key === 'ArrowLeft' || event.key === 'ArrowDown' || event.key === 'PageDown') next = current - (event.key === 'PageDown' ? 2 : 1);
        else if (event.key === 'ArrowRight' || event.key === 'ArrowUp' || event.key === 'PageUp') next = current + (event.key === 'PageUp' ? 2 : 1);
        else if (event.key === 'Home') next = 10;
        else if (event.key === 'End') next = 28;
        fontSizeSlider.value = String(Math.min(28, Math.max(10, next)));
        syncFontSizeSlider(true);
    });
    syncFontSizeSlider(true);
}

if (resetEditorSettingsButton) {
    resetEditorSettingsButton.addEventListener('click', () => {
        settingsType2Buttons.forEach(button => {
            const settingKey = button.getAttribute('data-setting');
            setToggleVisual(button, settingKey ? editorSettingDefaults[settingKey] : false);
            if (settingKey) applyEditorSetting(settingKey, editorSettingDefaults[settingKey]);
        });
        pywebview.api.topMost('disable');
        toggleWindowResize(false);
        setAnimDuration('restore');
        window.setConsoleVisible(false, true);
        if (fontSizeSlider) {
            fontSizeSlider.value = String(editorSettingDefaults.fontSize);
            syncFontSizeSlider(true);
        }
        notify('info', 'Window and editor preferences reset.');
    });
}

function layoutActiveEditor() {
    if (!sharedEditor || document.hidden || activeNavigationView !== 0) return;
    const width = editorContainer.clientWidth;
    const height = editorContainer.clientHeight;
    if (!width || !height) return;
    const actual = sharedEditor.getLayoutInfo();
    if (width === editorWidth && height === editorHeight &&
        actual.width === width && actual.height === height) return;
    sharedEditor.layout({ width, height });
    editorWidth = width;
    editorHeight = height;
}

const editorResizeObserver = new ResizeObserver(() => {
    if (windowResizeFrame) return;
    windowResizeFrame = requestAnimationFrame(() => {
        windowResizeFrame = null;
        layoutActiveEditor();
    });
});
editorResizeObserver.observe(editorContainer);
window.addEventListener('beforeunload', () => {
    if (activeFileConfirmation) activeFileConfirmation.cancel();
    if (notificationDismissTimer) clearTimeout(notificationDismissTimer);
    if (notificationRemoveTimer) clearTimeout(notificationRemoveTimer);
    editorResizeObserver.disconnect();
    if (windowResizeFrame) cancelAnimationFrame(windowResizeFrame);
    if (sharedEditor) {
        sharedEditor.setModel(null);
        sharedEditor.dispose();
    }
    Object.keys(editors).forEach(id => {
        if (editorSubscriptions[id]) editorSubscriptions[id].dispose();
        editors[id].dispose();
    });
});
document.addEventListener('visibilitychange', () => {
    if (!document.hidden) {
        layoutActiveEditor();
        flushFileChanges();
    }
});

window.addEventListener('resize', function() {
    if (windowResizeFrame) return;
    windowResizeFrame = requestAnimationFrame(() => {
        windowResizeFrame = null;
        layoutActiveEditor();
    });
});

let dragRequestPending = false;

function beginWindowDrag(event) {
    if (event.button !== 0 || activeFileConfirmation || dragRequestPending) return;
    if (event.target.closest('#minimize, #maximize, #close, .top-navigation, button, input, textarea, select, a, [role="button"]')) return;
    if (!window.pywebview || !window.pywebview.api) return;
    event.preventDefault();
    event.stopPropagation();
    dragRequestPending = true;
    Promise.resolve().then(() => window.pywebview.api.startDrag()).catch(error => {
        console.error('Error starting window drag:', error);
    }).finally(() => {
        dragRequestPending = false;
    });
}

dragRegion.addEventListener('mousedown', beginWindowDrag);
dragRegion.addEventListener('dragstart', event => event.preventDefault());

handles.forEach(handle => {
    document.getElementById(`${handle}-handle`).addEventListener('mousedown', function(event) {
        if (event.which === 1 && !resizeState) {
            event.preventDefault();
            event.stopPropagation();
            window.pywebview.api.startResize(handle);
        }
    });
});

const filesToggle = document.getElementById('filesToggle');
const explorerContents = leftContainer.querySelector('.bottom-left-container');
let explorerAnimation = null;
let explorerSavedWidth = '';
function settleExplorer(open) {
    explorerAnimation?.cancel();
    explorerAnimation = null;
    leftContainer.style.width = explorerSavedWidth;
    explorerContents.style.width = '';
    leftContainer.hidden = !open;
    leftContainer.inert = !open;
    leftContainer.removeAttribute('aria-hidden');
    filesToggle.setAttribute('aria-expanded', String(open));
    filesToggle.title = open ? 'Hide files' : 'Show files';
    layoutActiveEditor();
}
function toggleExplorer() {
    const open = filesToggle.getAttribute('aria-expanded') !== 'true';
    const start = leftContainer.hidden ? 0 : leftContainer.getBoundingClientRect().width;
    if (!explorerAnimation) explorerSavedWidth = leftContainer.style.width;
    explorerAnimation?.cancel();
    explorerAnimation = null;
    leftContainer.style.width = explorerSavedWidth;
    leftContainer.hidden = false;
    const expandedWidth = leftContainer.getBoundingClientRect().width;
    // Keep filenames at their full width while the outer panel clips/slides.
    explorerContents.style.width = Math.max(0, expandedWidth - 1) + 'px';
    leftContainer.inert = !open;
    leftContainer.setAttribute('aria-hidden', String(!open));
    filesToggle.setAttribute('aria-expanded', String(open));
    filesToggle.title = open ? 'Hide files' : 'Show files';
    if (!open && leftContainer.contains(document.activeElement)) filesToggle.focus();
    if (reduceMotion || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        settleExplorer(open);
        return;
    }
    const animation = leftContainer.animate([
        { width: start + 'px' },
        { width: (open ? expandedWidth : 0) + 'px' }
    ], { duration: 180, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'both' });
    explorerAnimation = animation;
    animation.finished.then(() => {
        if (explorerAnimation === animation) settleExplorer(open);
    }).catch(() => {});
}
function initializeWorkspace() {
    leftContainer.hidden = filesToggle.getAttribute('aria-expanded') !== 'true';
    leftContainer.inert = leftContainer.hidden;
    filesToggle.title = leftContainer.hidden ? 'Show files' : 'Hide files';
    mainBackground.append(leftContainer);
    const toolbar = document.querySelector('.tabs-wrapper');
    const workspace = document.createElement('div');
    workspace.className = 'editor-workspace';
    const tools = document.createElement('div');
    tools.className = 'workspace-tools';
    tools.setAttribute('role', 'group');
    tools.setAttribute('aria-label', 'Editor actions');
    const toolsMain = document.createElement('div');
    toolsMain.className = 'workspace-tools-main';
    const toolsStatus = document.createElement('div');
    toolsStatus.className = 'workspace-tools-status';
    toolsMain.append(executeButton, document.getElementById('clear'));
    toolsStatus.append(document.querySelector('.holder'), attachButton);
    tools.append(toolsMain, toolsStatus);
    editorContainer.before(workspace);
    const consolePanel = document.getElementById('consolePanel');
    workspace.append(editorContainer, consolePanel, tools);
    toolbar.append(filesToggle);
    document.querySelector('.actions').remove();
    executeButton.title = 'Run script';
    document.getElementById('clear').title = 'Clear editor';
    document.getElementById('windowPanel').hidden = false;
    document.getElementById('editorPanel').hidden = true;
    themePanel.hidden = true;
    resetEditorSettingsButton.hidden = false;
    setStatus(connectionState);
    updateEditorTheme();
    layoutActiveEditor();
}
initializeWorkspace();
filesToggle.addEventListener('click', toggleExplorer);

function applySidebarResize() {
    sidebarResizeFrame = null;
    const requestedWidth = sidebarEdge - sidebarResizeX;
    const width = Math.max(170, Math.min(requestedWidth, mainBackground.clientWidth * .4));
    leftContainer.style.width = width + 'px';
}

function initResize(e) {
    if (explorerAnimation) settleExplorer(true);
    const bounds = leftContainer.getBoundingClientRect();
    sidebarEdge = bounds.right;
    sidebarResizeX = e.clientX;
    window.addEventListener('mousemove', startResizing, false);
    window.addEventListener('mouseup', stopResizing, false);
}

function startResizing(e) {
    sidebarResizeX = e.clientX;
    if (!sidebarResizeFrame) sidebarResizeFrame = requestAnimationFrame(applySidebarResize);
}

function stopResizing(e) {
    window.removeEventListener('mousemove', startResizing, false);
    window.removeEventListener('mouseup', stopResizing, false);
    if (sidebarResizeFrame) {
        cancelAnimationFrame(sidebarResizeFrame);
        sidebarResizeFrame = null;
        sidebarResizeX = e.clientX;
        applySidebarResize();
    }
}

resizeHandle.addEventListener('mousedown', initResize, false);

(() => {
    const tip = document.createElement('div');
    tip.id = 'appTooltip';
    tip.setAttribute('role', 'tooltip');
    tip.setAttribute('aria-hidden', 'true');
    document.body.appendChild(tip);
    const CANDIDATES = '[data-tooltip], [title], button[aria-label], [role="button"][aria-label]';
    let active = null;
    let showTimer = 0;
    let hideTimer = 0;

    function adoptTitle(el) {
        if (!el || el.nodeType !== 1 || !el.hasAttribute('title')) return;
        const value = el.getAttribute('title');
        el.removeAttribute('title');
        if (value && value.trim()) el.dataset.tooltip = value.trim();
    }
    function adoptTree(root) {
        if (root.nodeType === 1) adoptTitle(root);
        if (root.querySelectorAll) root.querySelectorAll('[title]').forEach(adoptTitle);
    }
    adoptTree(document.body);
    new MutationObserver(records => {
        for (const record of records) adoptTitle(record.target);
    }).observe(document.body, { subtree: true, attributes: true, attributeFilter: ['title'] });

    function tooltipText(el) {
        if (!el) return '';
        if (el.hasAttribute('title')) adoptTitle(el);
        if (el.dataset.tooltip) return el.dataset.tooltip;
        if (el.tagName === 'BUTTON' || el.getAttribute('role') === 'button') {
            return (el.getAttribute('aria-label') || '').trim();
        }
        return '';
    }
    function positionTip() {
        if (!active || !tip.textContent) return;
        tip.style.left = '0px';
        tip.style.top = '0px';
        const rect = active.getBoundingClientRect();
        const width = tip.offsetWidth;
        const height = tip.offsetHeight;
        const gap = 8;
        let x = rect.left + rect.width / 2 - width / 2;
        x = Math.max(6, Math.min(x, window.innerWidth - width - 6));
        let y = rect.top - height - gap;
        let placement = 'above';
        if (y < 6) {
            y = rect.bottom + gap;
            placement = 'below';
        }
        tip.dataset.placement = placement;
        tip.style.left = Math.round(x) + 'px';
        tip.style.top = Math.round(y) + 'px';
    }
    function showTip(el, immediate) {
        const text = tooltipText(el);
        if (!text) return;
        clearTimeout(hideTimer);
        clearTimeout(showTimer);
        active = el;
        const present = () => {
            if (active !== el) return;
            if (!el.isConnected) { hideTip(true); return; }
            tip.textContent = tooltipText(el);
            tip.classList.add('show');
            tip.setAttribute('aria-hidden', 'false');
            positionTip();
        };
        if (immediate) present();
        else showTimer = setTimeout(present, 260);
    }
    function hideTip(immediate) {
        clearTimeout(showTimer);
        clearTimeout(hideTimer);
        active = null;
        const done = () => {
            tip.classList.remove('show');
            tip.setAttribute('aria-hidden', 'true');
        };
        if (immediate) done();
        else hideTimer = setTimeout(done, 60);
    }
    document.addEventListener('pointerover', event => {
        const el = event.target instanceof Element ? event.target.closest(CANDIDATES) : null;
        if (el === active && tip.classList.contains('show')) return;
        if (!el) { hideTip(false); return; }
        showTip(el, false);
    });
    document.addEventListener('pointerout', event => {
        if (!active) return;
        const related = event.relatedTarget;
        if (related instanceof Node && active.contains(related)) return;
        hideTip(false);
    });
    document.addEventListener('pointerdown', () => hideTip(true), true);
    document.addEventListener('scroll', () => hideTip(true), true);
    window.addEventListener('resize', () => hideTip(true));
    window.addEventListener('blur', () => hideTip(true));
    document.addEventListener('keydown', event => {
        if (event.key === 'Escape') hideTip(true);
    });
})();

/* Embedded console */
const consoleController = (() => {
    const panel = document.getElementById('consolePanel');
    if (!panel) return null;
    const titleElement = document.getElementById('consoleTitle');
    const metaElement = document.getElementById('consoleMeta');
    const consoleToggle = document.getElementById('consoleToggle');
    const resizer = document.getElementById('consoleResizer');
    const clearButton = document.getElementById('consoleClearButton');
    const copyButton = document.getElementById('consoleCopyButton');
    const output = document.getElementById('consoleOutput');
    const jumpButton = document.getElementById('consoleJump');
    const searchInput = document.getElementById('consoleFilter');
    const searchClear = document.getElementById('consoleSearchClear');
    const levelDropdown = document.getElementById('consoleLevelDropdown');
    const levelTrigger = document.getElementById('consoleLevelTrigger');
    const levelTriggerLabel = document.getElementById('consoleLevelTriggerLabel');
    const levelTriggerCount = document.getElementById('consoleLevelTriggerCount');
    const levelMenu = document.getElementById('consoleLevelMenu');
    const filterOptions = Array.from(levelMenu.querySelectorAll('.console-level-option'));
    const inputForm = document.getElementById('consoleInputForm');
    const inputField = document.getElementById('consoleInput');
    const inputSubmit = document.getElementById('consoleInputSubmit');
    const levelLabels = { all: 'All', warning: 'Warnings', error: 'Errors' };
    const messageTypeMapping = {
        'Enum.MessageType.MessageOutput': 'message',
        'Enum.MessageType.MessageInfo': 'info',
        'Enum.MessageType.MessageError': 'error',
        'Enum.MessageType.MessageWarning': 'warning'
    };
    const CLOSE_MARGIN = 28;
    const CONSOLE_MIN_HEIGHT = 110;
    const CONSOLE_DEFAULT_HEIGHT = 204;
    const CONSOLE_EDITOR_RESERVE = 180;
    const consoleReduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    let activeLevel = 'all';
    let copyResetTimer = 0;
    let updateQueued = false;
    let inputRequest = null;
    let checkingInput = false;

    function isNearBottom() {
        return output.scrollHeight - output.scrollTop - output.clientHeight <= CLOSE_MARGIN;
    }
    function scrollToLatest(behavior) {
        output.scrollTo({
            top: output.scrollHeight,
            behavior: behavior || (consoleReduceMotion.matches ? 'auto' : 'smooth')
        });
    }
    function updateJump() {
        const canScroll = output.scrollHeight > output.clientHeight + 1;
        jumpButton.hidden = !canScroll || isNearBottom();
    }
    function rowType(row) {
        const type = row.dataset.type;
        if (type) return type;
        if (row.classList.contains('error')) return 'error';
        if (row.classList.contains('warning')) return 'warning';
        if (row.classList.contains('info')) return 'info';
        return 'message';
    }
    function matchesFilters(row) {
        if (activeLevel === 'warning' && rowType(row) !== 'warning') return false;
        if (activeLevel === 'error' && rowType(row) !== 'error') return false;
        const query = searchInput.value.trim().toLowerCase();
        if (query && !(row.dataset.search || '').includes(query)) return false;
        return true;
    }
    function applyFilters() {
        const rows = Array.from(output.children);
        let warnings = 0;
        let errors = 0;
        for (const row of rows) {
            const type = rowType(row);
            if (type === 'warning') warnings += 1;
            if (type === 'error') errors += 1;
            row.hidden = !matchesFilters(row);
        }
        const total = rows.length;
        const counts = { all: total, warning: warnings, error: errors };
        for (const option of filterOptions) {
            const key = option.dataset.filter;
            const badge = option.querySelector('.console-count');
            if (badge) badge.textContent = String(counts[key] || 0);
            option.dataset.nonzero = String((counts[key] || 0) > 0);
            option.setAttribute('aria-selected', String(key === activeLevel));
        }
        levelTriggerLabel.textContent = levelLabels[activeLevel];
        const activeCount = counts[activeLevel] || 0;
        levelTriggerCount.textContent = String(activeCount);
        levelTriggerCount.hidden = activeCount === 0;
        levelTrigger.dataset.level = activeLevel;
        if (metaElement) {
            if (total === 0) metaElement.textContent = '0 lines';
            else if (activeLevel === 'all') metaElement.textContent = total === 1 ? '1 line' : total + ' lines';
            else metaElement.textContent = activeCount + ' of ' + total;
        }
        searchClear.hidden = searchInput.value === '';
        updateJump();
    }
    function scheduleUpdate() {
        if (updateQueued) return;
        updateQueued = true;
        requestAnimationFrame(() => {
            updateQueued = false;
            applyFilters();
        });
    }

    const observer = new MutationObserver(scheduleUpdate);
    observer.observe(output, { childList: true });

    searchInput.addEventListener('input', () => {
        applyFilters();
        if (isNearBottom()) scrollToLatest('auto');
    });
    searchInput.addEventListener('keydown', event => {
        if (event.key === 'Escape') {
            if (searchInput.value) {
                searchInput.value = '';
                applyFilters();
            } else {
                searchInput.blur();
            }
            event.stopPropagation();
        }
    });
    searchClear.addEventListener('click', () => {
        searchInput.value = '';
        applyFilters();
        searchInput.focus();
    });

    function setLevelMenu(open, focusSelected = false) {
        levelMenu.hidden = !open;
        levelTrigger.setAttribute('aria-expanded', String(open));
        if (open && focusSelected) {
            const selected = filterOptions.find(option => option.dataset.filter === activeLevel);
            (selected || filterOptions[0]).focus();
        }
    }
    levelTrigger.addEventListener('click', () => setLevelMenu(levelMenu.hidden, true));
    levelTrigger.addEventListener('keydown', event => {
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
            event.preventDefault();
            setLevelMenu(true, true);
        }
    });
    filterOptions.forEach(option => {
        option.addEventListener('click', () => {
            activeLevel = option.dataset.filter;
            setLevelMenu(false);
            levelTrigger.focus();
            applyFilters();
            if (isNearBottom()) scrollToLatest('auto');
        });
    });
    levelMenu.addEventListener('keydown', event => {
        if (event.key === 'Escape') {
            event.preventDefault();
            event.stopPropagation();
            setLevelMenu(false);
            levelTrigger.focus();
            return;
        }
        if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
        event.preventDefault();
        const index = filterOptions.indexOf(document.activeElement);
        const step = event.key === 'ArrowDown' ? 1 : -1;
        const next = (index + step + filterOptions.length) % filterOptions.length;
        filterOptions[next].focus();
    });
    document.addEventListener('pointerdown', event => {
        if (!levelDropdown.contains(event.target)) setLevelMenu(false);
    });
    panel.addEventListener('keydown', event => {
        if (!(event.ctrlKey || event.metaKey) || event.altKey || event.key.toLowerCase() !== 'f') return;
        if (event.target === inputField) return;
        event.preventDefault();
        event.stopPropagation();
        searchInput.focus();
        searchInput.select();
    });
    output.addEventListener('scroll', updateJump, { passive: true });
    jumpButton.addEventListener('click', () => scrollToLatest());

    setInterval(async () => {
        if (panel.hidden || document.hidden || checkingInput || !window.pywebview || !window.pywebview.api) return;
        checkingInput = true;
        try {
            const id = await window.pywebview.api.ConsoleInputPending();
            inputForm.hidden = !id;
            if (id !== inputRequest) {
                inputRequest = id;
                inputField.value = '';
                if (id && !panel.hidden) {
                    inputField.focus();
                    scrollToLatest('auto');
                }
            }
        } catch (error) {
            inputForm.hidden = true;
        } finally {
            checkingInput = false;
        }
    }, 100);
    inputForm.addEventListener('submit', async event => {
        event.preventDefault();
        if (!inputRequest || inputField.disabled) return;
        inputField.disabled = true;
        if (inputSubmit) inputSubmit.disabled = true;
        try {
            if (await window.pywebview.api.ConsoleInputSubmit(inputRequest, inputField.value)) {
                inputField.value = '';
                inputForm.hidden = true;
                inputRequest = null;
            }
        } catch (error) {
        } finally {
            inputField.disabled = false;
            if (inputSubmit) inputSubmit.disabled = false;
        }
    });

    function syncVisibilityState(open) {
        if (!consoleToggle) return;
        consoleToggle.setAttribute('data-enabled', String(open));
        consoleToggle.setAttribute('aria-pressed', String(open));
        consoleToggle.classList.toggle('on', open);
    }
    function setVisible(open, syncBackend = false) {
        const next = Boolean(open);
        if (panel.hidden === !next) {
            syncVisibilityState(next);
        } else {
            panel.hidden = !next;
            syncVisibilityState(next);
            if (next) {
                applyFilters();
                scrollToLatest('auto');
                if (!inputForm.hidden) inputField.focus();
                requestAnimationFrame(() => {
                    layoutActiveEditor();
                    scrollToLatest('auto');
                });
            } else {
                setLevelMenu(false);
                layoutActiveEditor();
                if (panel.contains(document.activeElement) && typeof document.activeElement.blur === 'function') {
                    document.activeElement.blur();
                }
            }
        }
        if (syncBackend && window.pywebview && window.pywebview.api && pywebview.api.SetConsoleVisible) {
            try {
                const result = pywebview.api.SetConsoleVisible(next);
                if (result && typeof result.catch === 'function') result.catch(() => {});
            } catch (error) {}
        }
    }
    function setTitle(title) {
        if (titleElement) titleElement.textContent = String(title ?? 'Console');
    }
    function clear() {
        output.innerHTML = '';
        output.scrollTop = 0;
        applyFilters();
    }
    function consolePrintMessages(messages) {
        if (!Array.isArray(messages) || !messages.length) return;
        const nearBottom = isNearBottom();
        const fragment = document.createDocumentFragment();
        for (const entry of messages) {
            if (!Array.isArray(entry)) continue;
            const message = entry[0];
            const type = entry[1] || 'Enum.MessageType.MessageOutput';
            const kind = messageTypeMapping[type] || 'message';
            const now = new Date();
            const hours = now.getHours().toString().padStart(2, '0');
            const minutes = now.getMinutes().toString().padStart(2, '0');
            const seconds = now.getSeconds().toString().padStart(2, '0');
            const row = document.createElement('div');
            row.className = 'console-log-row ' + kind;
            row.dataset.type = kind;
            const text = String(message);
            row.dataset.search = text.toLowerCase();
            const time = document.createElement('span');
            time.className = 'console-log-time';
            time.textContent = hours + ':' + minutes + ':' + seconds;
            const mark = document.createElement('span');
            mark.className = 'console-log-mark';
            mark.setAttribute('aria-hidden', 'true');
            const body = document.createElement('span');
            body.className = 'console-log-message';
            body.textContent = text;
            row.append(time, mark, body);
            fragment.appendChild(row);
        }
        if (!fragment.childNodes.length) return;
        output.appendChild(fragment);
        while (output.childElementCount > 2000) output.firstElementChild.remove();
        applyFilters();
        if (nearBottom) scrollToLatest('auto');
        else updateJump();
    }

    function consoleMaxHeight() {
        const workspace = panel.parentElement;
        const available = workspace ? workspace.clientHeight : window.innerHeight;
        return Math.max(CONSOLE_MIN_HEIGHT, available - CONSOLE_EDITOR_RESERVE);
    }
    function setConsoleHeight(height) {
        const next = Math.round(Math.min(Math.max(height, CONSOLE_MIN_HEIGHT), consoleMaxHeight()));
        panel.style.height = next + 'px';
        resizer.setAttribute('aria-valuenow', String(next));
    }
    let resizingConsole = false;
    let resizeStartY = 0;
    let resizeStartHeight = 0;
    resizer.addEventListener('pointerdown', event => {
        if (event.button !== 0) return;
        event.preventDefault();
        resizingConsole = true;
        resizeStartY = event.clientY;
        resizeStartHeight = panel.getBoundingClientRect().height;
        panel.classList.add('resizing');
        document.body.classList.add('console-resizing');
        if (resizer.setPointerCapture) resizer.setPointerCapture(event.pointerId);
    });
    resizer.addEventListener('pointermove', event => {
        if (!resizingConsole) return;
        setConsoleHeight(resizeStartHeight + (resizeStartY - event.clientY));
    });
    function finishConsoleResize(event) {
        if (!resizingConsole) return;
        resizingConsole = false;
        panel.classList.remove('resizing');
        document.body.classList.remove('console-resizing');
        if (event && resizer.hasPointerCapture && resizer.hasPointerCapture(event.pointerId)) {
            resizer.releasePointerCapture(event.pointerId);
        }
        layoutActiveEditor();
    }
    resizer.addEventListener('pointerup', finishConsoleResize);
    resizer.addEventListener('pointercancel', finishConsoleResize);
    resizer.addEventListener('lostpointercapture', () => {
        if (resizingConsole) finishConsoleResize(null);
    });
    resizer.addEventListener('dblclick', () => setConsoleHeight(CONSOLE_DEFAULT_HEIGHT));
    resizer.addEventListener('keydown', event => {
        let delta = null;
        if (event.key === 'ArrowUp') delta = 16;
        else if (event.key === 'ArrowDown') delta = -16;
        else if (event.key === 'Home') delta = CONSOLE_MIN_HEIGHT - panel.getBoundingClientRect().height;
        else if (event.key === 'End') delta = consoleMaxHeight() - panel.getBoundingClientRect().height;
        if (delta === null) return;
        event.preventDefault();
        setConsoleHeight(panel.getBoundingClientRect().height + delta);
    });
    window.addEventListener('resize', () => {
        const max = consoleMaxHeight();
        resizer.setAttribute('aria-valuemax', String(max));
        if (!panel.hidden && panel.getBoundingClientRect().height > max) setConsoleHeight(max);
    });

    function flashCopy(state, message) {
        if (!copyButton) return;
        clearTimeout(copyResetTimer);
        copyButton.classList.remove('copied', 'failed');
        if (state) copyButton.classList.add(state);
        copyButton.dataset.tooltip = message;
        copyResetTimer = setTimeout(() => {
            copyButton.classList.remove('copied', 'failed');
            copyButton.dataset.tooltip = 'Copy visible output';
        }, 1300);
    }
    clearButton.addEventListener('click', () => {
        clear();
        if (window.pywebview && window.pywebview.api && pywebview.api.ConsoleClear) {
            pywebview.api.ConsoleClear().catch(() => {});
        }
    });
    copyButton.addEventListener('click', async () => {
        const rows = Array.from(output.children).filter(row => !row.hidden);
        const text = rows.map(row => {
            const body = row.querySelector('.console-log-message');
            return body ? body.textContent : row.textContent;
        }).join('\n');
        if (!text) {
            flashCopy('failed', 'Nothing to copy');
            return;
        }
        let copied = false;
        if (navigator.clipboard && navigator.clipboard.writeText) {
            try {
                await navigator.clipboard.writeText(text);
                copied = true;
            } catch (error) {}
        }
        if (!copied) {
            const textarea = document.createElement('textarea');
            textarea.value = text;
            textarea.style.position = 'fixed';
            textarea.style.opacity = '0';
            document.body.appendChild(textarea);
            textarea.select();
            try {
                copied = document.execCommand('copy');
            } catch (error) {}
            document.body.removeChild(textarea);
        }
        flashCopy(copied ? 'copied' : 'failed', copied ? 'Copied' : 'Copy failed');
    });
    applyFilters();
    resizer.setAttribute('aria-valuemax', String(consoleMaxHeight()));
    return { setVisible, setTitle, consolePrintMessages, clear };
})();
window.setConsoleVisible = (open, syncBackend = false) => consoleController?.setVisible(open, syncBackend);
window.setConsoleTitle = title => consoleController?.setTitle(title);
window.consolePrintMessages = messages => consoleController?.consolePrintMessages(messages);
window.consoleClearOutput = () => consoleController?.clear();
