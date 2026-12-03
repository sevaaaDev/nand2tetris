#!/bin/bash

test_list="$(python codewriter_test.py)"
[ $? != "0" ] && exit 1

for f in $test_list; do
    if ! [ -f $f.vm.base ]
    then
        cp $f.vm $f.vm.base
    fi
    ! diff --color=always -u $f.vm.base $f.vm && {
        read -r -n 1 -p "Update? [y/N] " answer
        [[ $answer == [Yy] ]] && cp "$f.vm" "$f.vm.base" && printf "\nupdated $f.vm.base\n"
    }
done

exit 0
